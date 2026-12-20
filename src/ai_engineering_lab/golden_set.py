"""The golden set: questions whose correct answers we know."""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter


class ExpectedSource(BaseModel):
    model_config = ConfigDict(extra="forbid")  # an unknown field is an error

    fiscal_year: int
    fiscal_quarter: int | None
    page: int = Field(ge=1)


class GoldenQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    question: str = Field(min_length=1)
    ticker: str = Field(min_length=1)
    fiscal_year: int | None  # None = ask without a period
    fiscal_quarter: int | None
    expected_reason: Literal["ok", "off_topic", "insufficient_context"]
    expected_facts: list[str]  # every one of them must appear in the answer
    expected_sources: list[ExpectedSource]  # one of them in the top 5 is a hit
    split: Literal["practice", "held_out"]


def load_golden_set(path: Path) -> list[GoldenQuestion]:
    return TypeAdapter(list[GoldenQuestion]).validate_json(path.read_text())
