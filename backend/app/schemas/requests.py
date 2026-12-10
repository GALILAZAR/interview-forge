from typing import Annotated
from pydantic import BaseModel, EmailStr, Field, StringConstraints

NonEmpty = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50000)]


class Register(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class Login(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class StartInterview(BaseModel):
    role: NonEmpty
    resumeText: NonEmpty
    totalQuestions: int = Field(default=5, ge=2, le=20)


class Answer(BaseModel):
    answer: NonEmpty


class CodeAnswer(BaseModel):
    code: NonEmpty
    language: str = Field(default="javascript", max_length=50)


class Speak(BaseModel):
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=3000)]
