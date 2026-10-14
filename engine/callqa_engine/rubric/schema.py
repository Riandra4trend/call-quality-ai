"""The rubric file format, validated when a rubric is loaded so a broken rubric never scores a call.

A rubric is YAML: an id, a version that is stored with every score, a pass mark, synonym groups and a list of
items. Each item has a ``type`` that selects its rule, a weight, a category and an optional ``critical`` flag: a
failed critical item fails the call whatever its score.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

ITEM_ID = r"^[a-z0-9][a-z0-9-]*$"


class Category(StrEnum):
    COMPLIANCE = "compliance"
    SERVICE = "service"
    CONVERSATION = "conversation"


class Scope(StrEnum):
    AGENT = "agent"
    CUSTOMER = "customer"
    ANY = "any"


class ItemType(StrEnum):
    REQUIRED_PHRASE = "required_phrase"
    FORBIDDEN_PHRASE = "forbidden_phrase"
    DEAD_AIR = "dead_air"
    TALK_RATIO = "talk_ratio"
    INTERRUPTIONS = "interruptions"
    SENTIMENT = "sentiment"
    LLM_JUDGEMENT = "llm_judgement"


class _Item(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(pattern=ITEM_ID, max_length=48)
    title: str = Field(min_length=1, max_length=80)
    description: str = ""
    category: Category
    weight: float = Field(gt=0, le=100)
    critical: bool = False
    applies_to: tuple[str, ...] = ()


class RequiredPhraseItem(_Item):
    type: Literal[ItemType.REQUIRED_PHRASE]
    speaker: Scope = Scope.AGENT
    phrases: tuple[str, ...] = Field(min_length=1)
    max_gap: int = Field(default=1, ge=0, le=4)
    within_seconds: float | None = Field(default=None, gt=0)
    in_last_seconds: float | None = Field(default=None, gt=0)
    before: str | None = None
    after: str | None = None


class ForbiddenPhraseItem(_Item):
    type: Literal[ItemType.FORBIDDEN_PHRASE]
    speaker: Scope = Scope.AGENT
    phrases: tuple[str, ...] = Field(min_length=1)
    max_gap: int = Field(default=0, ge=0, le=4)
    negation_window: int = Field(default=2, ge=0, le=5)


class DeadAirItem(_Item):
    type: Literal[ItemType.DEAD_AIR]
    max_seconds: float = Field(default=8.0, gt=0)
    max_hold_seconds: float = Field(default=120.0, gt=0)
    hold_phrases: tuple[str, ...] = ()


class TalkRatioItem(_Item):
    type: Literal[ItemType.TALK_RATIO]
    min_share: float = Field(default=0.3, ge=0, le=1)
    max_share: float = Field(default=0.7, ge=0, le=1)

    @model_validator(mode="after")
    def _bounds(self) -> TalkRatioItem:
        if self.min_share >= self.max_share:
            raise ValueError("min_share must be below max_share")
        return self


class InterruptionItem(_Item):
    type: Literal[ItemType.INTERRUPTIONS]
    max_count: int = Field(default=1, ge=0)
    min_overlap_seconds: float = Field(default=0.6, gt=0)
    backchannels: tuple[str, ...] = ()


class SentimentItem(_Item):
    type: Literal[ItemType.SENTIMENT]
    min_end: float = Field(default=-0.2, ge=-1, le=1)
    max_drop: float = Field(default=0.4, ge=0, le=2)


class JudgementItem(_Item):
    type: Literal[ItemType.LLM_JUDGEMENT]
    question: str = Field(min_length=8)
    evidence_speaker: Scope = Scope.AGENT
    min_quotes: int = Field(default=1, ge=1, le=5)


AnyItem = (
    RequiredPhraseItem
    | ForbiddenPhraseItem
    | DeadAirItem
    | TalkRatioItem
    | InterruptionItem
    | SentimentItem
    | JudgementItem
)
RubricItem = Annotated[AnyItem, Field(discriminator="type")]
PhraseItem = RequiredPhraseItem | ForbiddenPhraseItem


class Rubric(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(pattern=ITEM_ID)
    version: int = Field(ge=1)
    name: str = Field(min_length=1)
    language: str = "id"
    pass_score: float = Field(default=80.0, ge=0, le=100)
    synonyms: dict[str, tuple[str, ...]] = Field(default_factory=dict)
    items: tuple[RubricItem, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def _references(self) -> Rubric:
        ids = [item.id for item in self.items]
        duplicates = sorted({item for item in ids if ids.count(item) > 1})
        if duplicates:
            raise ValueError(f"duplicate item ids: {', '.join(duplicates)}")
        required = {item.id for item in self.items if isinstance(item, RequiredPhraseItem)}
        for item in self.items:
            if not isinstance(item, RequiredPhraseItem):
                continue
            for reference in (item.before, item.after):
                if reference is not None and (reference == item.id or reference not in required):
                    raise ValueError(f"'{item.id}' refers to '{reference}', which is not another required phrase")
        return self

    def item(self, item_id: str) -> AnyItem | None:
        return next((item for item in self.items if item.id == item_id), None)
