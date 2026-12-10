"""Provider adapters. Credentials stay on the server; provider errors are sanitized."""
import base64
import json
import logging
import time
import httpx
from fastapi import HTTPException
from app.core.config import get_settings

log = logging.getLogger(__name__)


def ask_gemini(prompt, schema=None):
    settings = get_settings()
    if not settings.gemini_api_key:
        raise HTTPException(503, "Set GEMINI_API_KEY in backend/.env to start an AI interview.")
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    if schema is not None:
        body["generationConfig"] = {"responseMimeType": "application/json"}
    try:
        response = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent",
            headers={"x-goog-api-key": settings.gemini_api_key}, json=body, timeout=90
        )
        response.raise_for_status()
        parts = response.json()["candidates"][0]["content"]["parts"]
        result = "".join(part.get("text", "") for part in parts if not part.get("thought")).strip()
        if not result:
            raise ValueError("Empty AI response")
        if schema is None:
            return result
        if result.startswith("```"):
            result = result.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        return json.loads(result)
    except (httpx.HTTPError, KeyError, IndexError, ValueError, TypeError):
        log.warning("Gemini request failed")
        raise HTTPException(503, "The AI service is currently unavailable. Please try again later.")


def generate_audio(text):
    settings = get_settings()
    if not settings.murf_api_key:
        return None
    try:
        response = httpx.post("https://global.api.murf.ai/v1/speech/stream",
            headers={"api-key": settings.murf_api_key},
            json={"text": text[:3000], "voiceId": "en-US-natalie", "model": "FALCON",
                  "multiNativeLocale": "en-US", "sampleRate": 24000, "format": "MP3"}, timeout=45)
        response.raise_for_status()
        return base64.b64encode(response.content).decode("ascii")
    except httpx.HTTPError:
        log.warning("Murf audio generation failed; continuing in text mode")
        return None


def transcribe_audio(data):
    settings = get_settings()
    if settings.gemini_api_key:
        if data.startswith(b"RIFF"):
            mime_type = "audio/wav"
        elif data.startswith(b"ID3") or data.startswith(b"\xff\xfb"):
            mime_type = "audio/mpeg"
        elif data.startswith(b"OggS"):
            mime_type = "audio/ogg"
        elif data.startswith(b"\x00\x00\x00") and b"ftyp" in data[:32]:
            mime_type = "audio/mp4"
        else:
            mime_type = "audio/webm"
        body = {
            "contents": [{"parts": [
                {"inlineData": {"mimeType": mime_type, "data": base64.b64encode(data).decode("ascii")}},
                {"text": "Transcribe this audio exactly. Return only the spoken text, with no additional commentary."},
            ]}],
        }
        models = list(dict.fromkeys([
            settings.gemini_transcription_model,
            settings.gemini_model,
            "gemini-2.5-flash",
        ]))
        for model in models:
            try:
                response = httpx.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                    headers={"x-goog-api-key": settings.gemini_api_key},
                    json=body,
                    timeout=90,
                )
                response.raise_for_status()
                candidates = response.json().get("candidates") or []
                if not candidates:
                    continue
                parts = candidates[0].get("content", {}).get("parts") or []
                text = "".join(part.get("text", "") for part in parts if not part.get("thought")).strip()
                if text:
                    return text
            except httpx.HTTPError as exc:
                log.warning("Gemini transcription model %s failed: %s", model, exc)
            except (KeyError, IndexError, TypeError, ValueError):
                log.warning("Gemini transcription model %s returned an invalid response", model)

    key = settings.assemblyai_api_key
    if not key:
        raise HTTPException(503, "Voice transcription is unavailable. You can type your answer.")
    try:
        with httpx.Client(base_url="https://api.assemblyai.com/v2", headers={"authorization": key}, timeout=30) as client:
            upload = client.post("/upload", content=data)
            upload.raise_for_status()
            job = client.post("/transcript", json={"audio_url": upload.json()["upload_url"], "speech_models": ["universal-2"]})
            job.raise_for_status()
            job_id = job.json()["id"]
            deadline = time.monotonic() + 120
            while time.monotonic() < deadline:
                result = client.get(f"/transcript/{job_id}")
                result.raise_for_status()
                payload = result.json()
                if payload["status"] == "completed":
                    text = (payload.get("text") or "").strip()
                    if not text:
                        raise HTTPException(400, "No speech detected. Please record again or type your answer.")
                    return text
                if payload["status"] == "error":
                    break
                time.sleep(2)
    except (httpx.HTTPError, KeyError, ValueError):
        log.warning("AssemblyAI transcription failed")
    raise HTTPException(503, "Speech-to-text service is currently unavailable.")
