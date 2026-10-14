from __future__ import annotations

import json
from collections.abc import Sequence

import httpx
from engine_support import AGENT, CUSTOMER, context, demo_rubric, line

from callqa_engine.judge.base import JudgeLine, JudgeVerdict, Quote, Verdict
from callqa_engine.judge.fake import KeywordJudge
from callqa_engine.judge.openai_compat import OpenAICompatibleJudge
from callqa_engine.judge.verify import Problem, verify_verdict
from callqa_engine.rubric.engine import RubricEngine
from callqa_engine.rubric.results import ItemStatus, Reason
from callqa_engine.rubric.schema import JudgementItem, Scope
from callqa_shared.speech import ChannelLayout

EMPATHY = JudgementItem.model_validate(
    {
        "id": "empathy",
        "title": "Empathy",
        "category": "service",
        "weight": 8,
        "type": "llm_judgement",
        "question": "Does the agent acknowledge the customer's concern with empathy?",
    }
)
LINES = [
    line(1, AGENT, 0.0, 4.0, "Selamat pagi, ada yang bisa dibantu?"),
    line(2, CUSTOMER, 4.5, 9.0, "Saya kecewa, tagihan saya dobel bulan ini."),
    line(3, AGENT, 9.5, 14.0, "Mohon maaf atas ketidaknyamanannya Pak, saya mengerti."),
]
JUDGE_LINES = [JudgeLine(item.id, item.speaker, item.start, item.end, item.text) for item in LINES]
MARKERS = {"empathy": ["mohon maaf atas", "saya mengerti"]}


class ScriptedJudge:
    def __init__(self, verdict: JudgeVerdict) -> None:
        self._verdict = verdict

    @property
    def name(self) -> str:
        return "scripted"

    def assess(self, item: JudgementItem, lines: Sequence[JudgeLine]) -> JudgeVerdict:
        return self._verdict


def test_keyword_judge_quotes_the_exact_words() -> None:
    verdict = KeywordJudge(MARKERS).assess(EMPATHY, JUDGE_LINES)
    assert verdict.verdict is Verdict.PASS
    assert verdict.quotes == (Quote("L003", 9.5, "Mohon maaf atas"),)


def test_keyword_judge_fails_quoting_the_moment_empathy_was_due() -> None:
    lines = [*JUDGE_LINES[:2], JudgeLine("L003", AGENT, 9.5, 12.0, "Tagihan sudah sesuai sistem.")]
    verdict = KeywordJudge(MARKERS).assess(EMPATHY, lines)
    assert verdict.verdict is Verdict.FAIL
    assert verdict.quotes[0].line_id == "L003"


def test_keyword_judge_without_markers_is_unsure() -> None:
    assert KeywordJudge({}).assess(EMPATHY, JUDGE_LINES).verdict is Verdict.UNSURE


def check(quotes: tuple[Quote, ...], scope: Scope = Scope.AGENT) -> list[Problem]:
    return verify_verdict(JudgeVerdict(Verdict.PASS, quotes, "", "m"), JUDGE_LINES, scope, speakers_known=True)


def test_verification_catches_every_kind_of_bad_quote() -> None:
    assert check((Quote("L003", 9.6, "saya MENGERTI"),)) == []
    assert check(()) == [Problem.TOO_FEW_QUOTES]
    assert check((Quote("L099", 9.6, "saya mengerti"),)) == [Problem.UNKNOWN_LINE]
    assert check((Quote("L003", 9.6, "saya sangat mengerti"),)) == [Problem.QUOTE_NOT_IN_LINE]
    assert check((Quote("L002", 4.5, "Saya kecewa"),)) == [Problem.WRONG_SPEAKER]
    assert check((Quote("L003", 30.0, "saya mengerti"),)) == [Problem.TIMESTAMP_MISMATCH]
    assert check((Quote("L002", 4.5, "Saya kecewa"),), Scope.ANY) == []


def empathy_result(judge: object, layout: ChannelLayout = ChannelLayout.STEREO) -> tuple[ItemStatus, Reason]:
    scorecard = RubricEngine(demo_rubric(), judge).score(context(LINES, layout=layout))  # type: ignore[arg-type]
    result = next(result for result in scorecard.items if result.item_id == "empathy")
    return result.status, result.reason


def test_a_hallucinated_quote_sends_the_item_to_a_reviewer() -> None:
    invented = ScriptedJudge(JudgeVerdict(Verdict.PASS, (Quote("L003", 9.5, "saya turut prihatin"),), "", "m"))
    assert empathy_result(invented) == (ItemStatus.NEEDS_REVIEW, Reason.UNVERIFIED_QUOTE)


def test_verified_verdicts_count_and_unsure_goes_to_review() -> None:
    assert empathy_result(KeywordJudge(MARKERS)) == (ItemStatus.PASS, Reason.JUDGE_PASS)
    unsure = ScriptedJudge(JudgeVerdict(Verdict.UNSURE, (), "", "m"))
    assert empathy_result(unsure) == (ItemStatus.NEEDS_REVIEW, Reason.JUDGE_UNSURE)
    assert empathy_result(None) == (ItemStatus.NOT_APPLICABLE, Reason.JUDGE_DISABLED)


def test_on_mono_a_judged_fail_goes_to_a_reviewer() -> None:
    failing = ScriptedJudge(JudgeVerdict(Verdict.FAIL, (Quote("L003", 9.5, "saya mengerti"),), "", "m"))
    assert empathy_result(failing, ChannelLayout.MONO) == (ItemStatus.NEEDS_REVIEW, Reason.SPEAKER_UNKNOWN)


def completion(content: str) -> httpx.Response:
    return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})


def test_openai_compatible_judge_sends_redacted_lines_and_parses_quotes() -> None:
    seen: list[httpx.Request] = []
    answer = {"verdict": "pass", "quotes": [{"line_id": "L003", "start": 9.5, "text": "saya mengerti"}]}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return completion(json.dumps(answer))

    judge = OpenAICompatibleJudge(
        "http://llm.test/v1", "sk-test", "local-model", transport=httpx.MockTransport(handler)
    )
    redacted = [*JUDGE_LINES, JudgeLine("L004", CUSTOMER, 15.0, 18.0, "NIK saya [NIK]")]
    verdict = judge.assess(EMPATHY, redacted)
    judge.close()
    assert verdict == JudgeVerdict(Verdict.PASS, (Quote("L003", 9.5, "saya mengerti"),), "", "local-model")
    request = seen[0]
    assert request.url.path == "/v1/chat/completions"
    assert request.headers["authorization"] == "Bearer sk-test"
    body = json.loads(request.content)
    assert body["response_format"] == {"type": "json_object"}
    assert "[L004 | 00:15.0 | customer] NIK saya [NIK]" in body["messages"][1]["content"]


def test_openai_compatible_judge_turns_failures_into_unsure() -> None:
    for response in (httpx.Response(500), completion("not json"), completion('{"verdict": "maybe"}')):
        judge = OpenAICompatibleJudge(
            "http://llm.test", "k", "m", transport=httpx.MockTransport(lambda _r, r=response: r)
        )
        assert judge.assess(EMPATHY, JUDGE_LINES).verdict is Verdict.UNSURE
        judge.close()


def test_a_misquoting_judge_is_caught_by_verification() -> None:
    judge = KeywordJudge(MARKERS, misquote_every=1)
    verdict = judge.assess(EMPATHY, JUDGE_LINES)
    assert verdict.quotes[0].text == "Mohon maaf atas dengan tulus"
    assert empathy_result(judge) == (ItemStatus.NEEDS_REVIEW, Reason.UNVERIFIED_QUOTE)
