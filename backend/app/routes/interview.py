from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import PlainTextResponse
from app.dependencies.auth import DB, CurrentUser
from app.schemas.requests import StartInterview, Answer, CodeAnswer, Speak
from app.repositories.interview_repository import owned_interview, serialize
from app.services import interview_service as service
from app.services.ai import transcribe_audio, generate_audio

router = APIRouter(prefix="/interview", tags=["Interviews"])


def ok(data):
    return {"success": True, "data": data}


def read_audio(audio):
    data = audio.file.read(20 * 1024 * 1024 + 1)
    if not data:
        raise HTTPException(400, "No audio file received.")
    if len(data) > 20 * 1024 * 1024:
        raise HTTPException(413, "Audio file must be under 20 MB.")
    return data


@router.post("/start", status_code=201)
def start(body: StartInterview, db: DB, user: CurrentUser):
    return ok(service.start(db, user, body))


@router.post("/transcribe")
def transcribe(user: CurrentUser, audio: Annotated[UploadFile, File()]):
    return ok({"text": transcribe_audio(read_audio(audio))})


@router.get("/{id}")
def get(id: UUID, db: DB, user: CurrentUser):
    return ok(serialize(owned_interview(db, id, user.id)))


@router.post("/{id}/answer")
def answer(id: UUID, body: Answer, db: DB, user: CurrentUser):
    return ok(service.answer(db, id, user.id, body.answer))


@router.post("/{id}/answer-audio")
def voice(id: UUID, db: DB, user: CurrentUser, audio: Annotated[UploadFile, File()]):
    service.active(db, id, user.id)
    text = transcribe_audio(read_audio(audio))
    return ok({**service.answer(db, id, user.id, text), "transcribedText": text})


@router.post("/{id}/code")
def code(id: UUID, body: CodeAnswer, db: DB, user: CurrentUser):
    return ok(service.code(db, id, user.id, body))


@router.post("/{id}/end")
def end(id: UUID, db: DB, user: CurrentUser):
    return ok(service.finish(db, id, user.id))


@router.post("/{id}/speak", response_class=PlainTextResponse)
def speak(id: UUID, body: Speak, db: DB, user: CurrentUser):
    owned_interview(db, id, user.id)
    audio = generate_audio(body.text)
    if not audio:
        raise HTTPException(503, "Voice generation is unavailable.")
    return audio + "\n"
