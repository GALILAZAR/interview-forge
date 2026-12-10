from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import CheckConstraint, DateTime, Float, ForeignKey, Index, Integer, Text, Uuid, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON
from app.database.connection import Base

JSON_TYPE = JSON().with_variant(JSONB(), "postgresql")


class User(Base):
    __tablename__ = "users"
    id = mapped_column(Uuid, primary_key=True, default=uuid4)
    email = mapped_column(Text, unique=True, nullable=False)
    name = mapped_column(Text, nullable=False)
    password = mapped_column(Text, nullable=False)
    picture = mapped_column(Text, default="", nullable=False)
    createdAt = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    lastLogin = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    __table_args__ = (CheckConstraint("email = lower(trim(email)) AND email <> ''"), CheckConstraint("trim(name) <> ''"))


class Resume(Base):
    __tablename__ = "resumes"
    id = mapped_column(Uuid, primary_key=True, default=uuid4)
    userId = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    fileName = mapped_column(Text, nullable=False)
    extractedText = mapped_column(Text, nullable=False)
    updatedAt = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class Interview(Base):
    __tablename__ = "interviews"
    id = mapped_column(Uuid, primary_key=True, default=uuid4)
    userId = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = mapped_column(Text, nullable=False)
    resumeText = mapped_column(Text, nullable=False)
    status = mapped_column(Text, default="in_progress", nullable=False)
    totalQuestions = mapped_column(Integer, nullable=False)
    currentQuestion = mapped_column(Integer, default=1, nullable=False)
    questions = mapped_column(JSON_TYPE, nullable=False)
    messages = mapped_column(JSON_TYPE, nullable=False)
    codeSubmissions = mapped_column(JSON_TYPE, default=list, nullable=False)
    lastAudio = mapped_column(Text, default="", nullable=False)
    feedback = mapped_column(JSON_TYPE, nullable=True)
    overallScore = mapped_column(Float, nullable=True)
    revision = mapped_column(Integer, default=1, nullable=False)
    createdAt = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    __mapper_args__ = {"version_id_col": revision}
    __table_args__ = (
        CheckConstraint("status IN ('in_progress', 'completed')"),
        CheckConstraint('"currentQuestion" BETWEEN 1 AND "totalQuestions"'),
        Index("interviews_user_history", userId, createdAt.desc(), id.desc()),
    )
