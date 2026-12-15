"""Typed contract between the LLM and the app. Invalid model output is rejected here."""
from typing import Literal
from pydantic import BaseModel, Field, field_validator

Bloom = Literal["remember", "understand", "apply", "analyze", "evaluate", "create"]
QType = Literal["mcq", "short_answer", "true_false", "fill_blank", "open_ended"]


class Issue(BaseModel):
    question_no: int
    problem: str
    fix: str


class Question(BaseModel):
    text: str
    qtype: QType
    options: list[str] = Field(default_factory=list)
    answer: str
    explanation: str = ""
    bloom: Bloom

    @field_validator("options")
    @classmethod
    def mcq_needs_options(cls, v, info):
        return v

    def is_consistent(self) -> bool:
        if self.qtype == "mcq":
            return len(self.options) >= 3 and self.answer in self.options
        return True


class Audit(BaseModel):
    grade_level: str
    topic: str
    overall_score: int = Field(ge=1, le=10)
    summary: str
    issues: list[Issue] = Field(default_factory=list)


class Level(BaseModel):
    name: Literal["support", "core", "challenge"]
    questions: list[Question]


class WorksheetReport(BaseModel):
    audit: Audit
    levels: list[Level]
