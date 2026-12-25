from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

Score = Annotated[float, Field(ge=0, le=100)]


class Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        str_max_length=60000,
        allow_inf_nan=False,
    )


class Input(Model):
    description: str = Field(min_length=10, max_length=12000, pattern=r"\w")
    title: str = Field(default="", max_length=120)


class Job(Model):
    title: str | None
    required: list[str]
    preferred: list[str]
    other: list[str]
    years: float | None
    education: list[str]
    responsibilities: list[str]
    softSkills: list[str]
    keywords: list[str]


class Resume(Model):
    text: str
    name: str | None
    sections: dict[str, str]
    skills: list[str]


class Breakdown(Model):
    requiredSkills: Score | None
    preferredSkills: Score | None
    keywordCoverage: Score | None
    experienceAlignment: Score | None
    textSimilarity: Score | None


class Evidence(Model):
    category: Literal[
        "requiredSkills",
        "preferredSkills",
        "keywordCoverage",
        "experienceAlignment",
        "textSimilarity",
    ]
    weight: Score
    detail: str


class Edit(Model):
    original: str
    suggested: str


class Check(Model):
    label: str
    passed: bool


class Advice(Model):
    strengths: list[str]
    improvementAreas: list[str]
    recommendations: list[str]
    summary: str
    resumeSuggestions: list[Edit]
    learningRoadmap: list[str]
    interviewTopics: list[str]
    mode: Literal["example", "live"]


class Analysis(Advice):
    analysisId: UUID
    overallScore: Score
    scoreBreakdown: Breakdown
    matchedSkills: list[str]
    missingRequiredSkills: list[str]
    missingPreferredSkills: list[str]
    uncertainSkills: list[str]
    formattingChecks: list[Check]
    evidence: list[Evidence]
    warnings: list[str]
    experience: list[str]
    job: Job
