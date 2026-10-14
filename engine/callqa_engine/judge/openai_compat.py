"""A judge over any OpenAI-compatible chat completions endpoint, hosted or self-hosted.

Only redacted lines are sent, each as ``[line id | mm:ss.s | speaker] text``. The model must answer with JSON:
a verdict and quotes that cite line ids and timestamps. Any transport error, refusal or malformed answer becomes
an ``unsure`` verdict, which routes the item to a reviewer instead of guessing; the cause goes to the log by
code only, never with call text.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence

import httpx
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from ..rubric.schema import JudgementItem
from .base import JudgeLine, JudgeVerdict, Quote, Verdict

log = logging.getLogger(__name__)

COMPLETIONS_PATH = "/chat/completions"
DEFAULT_TIMEOUT_S = 30.0
JSON_OBJECT = "json_object"
SYSTEM_PROMPT = (
    "You review Indonesian contact-centre calls for a quality team. Answer the question about the transcript "
    'with JSON only: {"verdict": "pass" | "fail" | "unsure", "quotes": [{"line_id": str, '
    '"start": number, "text": str}], "rationale": str}. Every quote must be copied exactly from the line '
    "it cites, from the speaker the question is about, with that line's start time in seconds. For a fail, "
    "quote the moment the behaviour was due. Answer unsure when the transcript does not settle the question."
)


class _QuoteOut(BaseModel):
    model_config = ConfigDict(extra="ignore")

    line_id: str
    start: float
    text: str = Field(min_length=1)


class _Answer(BaseModel):
    model_config = ConfigDict(extra="ignore")

    verdict: Verdict
    quotes: list[_QuoteOut] = Field(default_factory=list)
    rationale: str = ""


def format_line(line: JudgeLine) -> str:
    minutes, seconds = divmod(line.start, 60)
    return f"[{line.line_id} | {int(minutes):02d}:{seconds:04.1f} | {line.speaker.value}] {line.text}"


def build_messages(item: JudgementItem, lines: Sequence[JudgeLine]) -> list[dict[str, str]]:
    transcript = "\n".join(format_line(line) for line in lines)
    question = f"Question: {item.question}\nQuote lines spoken by: {item.evidence_speaker.value}\n\n{transcript}"
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": question}]


class OpenAICompatibleJudge:
    def __init__(
        self,
        base_url: str,
        api_key: str,
        model: str,
        timeout_s: float = DEFAULT_TIMEOUT_S,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._model = model
        self._client = httpx.Client(
            base_url=base_url.rstrip("/"),
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=timeout_s,
            transport=transport,
        )

    @property
    def name(self) -> str:
        return self._model

    def _unsure(self, cause: str) -> JudgeVerdict:
        log.warning("judge answer unusable", extra={"cause": cause, "model": self._model})
        return JudgeVerdict(Verdict.UNSURE, (), cause, self._model)

    def assess(self, item: JudgementItem, lines: Sequence[JudgeLine]) -> JudgeVerdict:
        payload = {
            "model": self._model,
            "temperature": 0,
            "response_format": {"type": JSON_OBJECT},
            "messages": build_messages(item, lines),
        }
        try:
            response = self._client.post(COMPLETIONS_PATH, json=payload)
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            answer = _Answer.model_validate_json(content)
        except httpx.HTTPError:
            return self._unsure("transport_error")
        except (KeyError, IndexError, TypeError, ValueError, ValidationError):
            return self._unsure("malformed_answer")
        quotes = tuple(Quote(quote.line_id, quote.start, quote.text) for quote in answer.quotes)
        return JudgeVerdict(answer.verdict, quotes, answer.rationale, self._model)

    def close(self) -> None:
        self._client.close()
