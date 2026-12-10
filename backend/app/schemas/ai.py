from typing import Literal
from pydantic import BaseModel, Field


class Question(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    type: Literal["behavioral", "technical"]
    isCodeQuestion: bool = False
    codeType: Literal["write", "fix", "explain"] | None = None
    codeLanguage: str | None = None
    codeSnippet: str | None = None


class Evaluation(BaseModel):
    isCorrect: bool
    score: float = Field(ge=0, le=100)
    feedback: str
    suggestions: str


class Category(BaseModel):
    score: float = Field(ge=0, le=100)
    comment: str


class Categories(BaseModel):
    communicationSkills: Category
    technicalKnowledge: Category
    problemSolving: Category
    codeQuality: Category
    confidence: Category


class Feedback(BaseModel):
    overallScore: float = Field(ge=0, le=100)
    categoryScores: Categories
    strengths: list[str]
    areasOfImprovement: list[str]
    finalAssessment: str
