from io import BytesIO
from typing import Annotated
from fastapi import APIRouter, File, HTTPException, UploadFile
from pypdf import PdfReader
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import func
from app.dependencies.auth import DB, CurrentUser
from app.models import Resume

router = APIRouter(prefix="/resume", tags=["Resume"])
MAX_BYTES = 5 * 1024 * 1024


def response(row):
    return {"success": True, "data": {"resumeId": row.id, "fileName": row.fileName,
            "preview": row.extractedText[:500], "text": row.extractedText}}


@router.post("/upload")
def upload(db: DB, user: CurrentUser, resume: Annotated[UploadFile, File()]):
    data = resume.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Resume must be under 5 MB.")
    if not data.startswith(b"%PDF-"):
        raise HTTPException(400, "Please upload a valid PDF.")
    try:
        reader = PdfReader(BytesIO(data))
        if reader.is_encrypted or len(reader.pages) > 50:
            raise ValueError("Unsupported PDF")
        text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()[:50000]
        if not text:
            raise ValueError("No text")
    except Exception:
        raise HTTPException(400, "Unable to extract text. Upload a text-based, unencrypted PDF.")
    stmt = insert(Resume).values(userId=user.id, fileName=(resume.filename or "resume.pdf")[:255], extractedText=text)
    stmt = stmt.on_conflict_do_update(index_elements=[Resume.userId], set_={
        "fileName": stmt.excluded.fileName, "extractedText": stmt.excluded.extractedText, "updatedAt": func.now()
    }).returning(Resume)
    row = db.scalar(stmt)
    db.commit()
    return response(row)


@router.get("/")
def get_resume(db: DB, user: CurrentUser):
    row = db.scalar(select(Resume).where(Resume.userId == user.id))
    if not row:
        raise HTTPException(404, "No resume found. Please upload one.")
    return response(row)
