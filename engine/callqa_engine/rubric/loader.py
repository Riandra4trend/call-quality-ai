"""Loading a rubric from YAML. Every problem is reported at load time with its location, never mid-scoring."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import ValidationError

from ..text.phrases import PhraseError
from .compiled import compile_rubric
from .schema import Rubric


class RubricError(Exception):
    code = "rubric_invalid"

    def __init__(self, source: str, problems: list[str]) -> None:
        super().__init__(f"{source}: {'; '.join(problems)}")
        self.source = source
        self.problems = problems


def _location(parts: tuple[int | str, ...]) -> str:
    return ".".join(str(part) for part in parts) or "rubric"


def parse_rubric(text: str, source: str = "rubric") -> Rubric:
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as error:
        mark = getattr(error, "problem_mark", None)
        where = f" at line {mark.line + 1}" if mark is not None else ""
        raise RubricError(source, [f"not valid YAML{where}"]) from error
    try:
        rubric = Rubric.model_validate(data)
    except ValidationError as error:
        problems = [f"{_location(item['loc'])}: {item['msg']}" for item in error.errors()]
        raise RubricError(source, problems) from error
    try:
        compile_rubric(rubric)
    except PhraseError as error:
        raise RubricError(source, [str(error)]) from error
    return rubric


def load_rubric(path: Path) -> Rubric:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise RubricError(path.name, ["cannot be read"]) from error
    return parse_rubric(text, path.name)
