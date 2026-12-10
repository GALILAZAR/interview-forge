from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm.exc import StaleDataError
from app.models import Interview


def owned_interview(db, interview_id, user_id):
    interview = db.scalar(select(Interview).where(Interview.id == interview_id, Interview.userId == user_id))
    if not interview:
        raise HTTPException(404, "Interview not found.")
    return interview


def save(db):
    try:
        db.commit()
    except StaleDataError:
        db.rollback()
        raise HTTPException(409, "Interview changed. Reload before continuing.")


def serialize(interview):
    return {"_id": interview.id, **{column.name: getattr(interview, column.name)
            for column in Interview.__table__.columns if column.name not in ("id", "revision")}}
