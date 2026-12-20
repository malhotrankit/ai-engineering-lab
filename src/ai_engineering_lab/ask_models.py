from typing import Literal

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    ticker: str = Field(min_length=1, max_length=10)
    fiscal_year: int | None = Field(default=None, ge=1990, le=2100)
    fiscal_quarter: int | None = Field(default=None, ge=1, le=4)


class Citation(BaseModel):
    ticker: str = Field(min_length=1)
    filing_type: Literal["10-K", "10-Q", "8-K"]
    fiscal_year: int = Field(ge=1990, le=2100)
    fiscal_quarter: int | None = Field(ge=1, le=4)
    page: int = Field(ge=1)
    quote: str = Field(min_length=1)


class AskResult(BaseModel):
    answer: str
    answerable: bool
    reason: Literal[
        "ok", "off_topic", "no_documents", "insufficient_context", "llm_unavailable"
    ]
    citations: list[Citation] = Field(default_factory=list)
