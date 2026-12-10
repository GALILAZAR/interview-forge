from math import ceil
from uuid import UUID
from fastapi import APIRouter, Query
from sqlalchemy import select, func, delete
from app.dependencies.auth import DB, CurrentUser
from app.models import Interview
from app.repositories.interview_repository import owned_interview, serialize

router = APIRouter(prefix="/history", tags=["History"])


@router.get("/")
def history(db: DB, user: CurrentUser, page: int = Query(1, ge=1, le=100000), limit: int = Query(10, ge=1, le=100)):
    condition = Interview.userId == user.id
    total = db.scalar(select(func.count()).select_from(Interview).where(condition))
    rows = db.scalars(select(Interview).where(condition).order_by(Interview.createdAt.desc(), Interview.id.desc())
                      .offset((page - 1) * limit).limit(limit)).all()
    entries = [{"_id": r.id, "role": r.role, "status": r.status, "overallScore": r.overallScore,
                "totalQuestions": r.totalQuestions, "createdAt": r.createdAt} for r in rows]
    return {"success": True, "data": {"entries": entries, "totalEntries": total, "totalPages": ceil(total / limit), "currentPage": page}}


@router.delete("/clear")
def clear(db: DB, user: CurrentUser):
    result = db.execute(delete(Interview).where(Interview.userId == user.id))
    db.commit()
    return {"success": True, "data": {"message": "All history cleared", "deletedCount": result.rowcount}}


@router.get("/{id}")
def get_item(id: UUID, db: DB, user: CurrentUser):
    return {"success": True, "data": serialize(owned_interview(db, id, user.id))}


@router.delete("/{id}")
def delete_item(id: UUID, db: DB, user: CurrentUser):
    db.delete(owned_interview(db, id, user.id))
    db.commit()
    return {"success": True, "data": {"message": "Interview deleted"}}
