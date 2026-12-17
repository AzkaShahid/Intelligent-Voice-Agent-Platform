from io import BytesIO
from time import perf_counter
from threading import Lock

import numpy as np

from scipy.io import wavfile
from scipy.signal import resample_poly
from math import gcd

from fastapi import (
    APIRouter,
    HTTPException,
    UploadFile,
    File,
)

from app.audio.stt import transcribe_array
from app.agent.voice_agent import VoiceAgent


router = APIRouter(
    prefix="/voice",
    tags=["Browser Voice"],
)

SESSIONS = {}
SESSION_LOCK = Lock()
PROCESSING_LOCK = Lock()

MAX_AUDIO_BYTES = 5 * 1024 * 1024
MAX_AUDIO_SECONDS = 30
MAX_SESSIONS = 100


def decode_wav(raw_audio):

    try:
        sample_rate, audio = wavfile.read(
            BytesIO(raw_audio)
        )
    except Exception as exc:
        raise ValueError("Invalid WAV audio") from exc

    if sample_rate <= 0 or audio.size == 0:
        raise ValueError("Empty or invalid audio")

    if len(audio) / sample_rate > MAX_AUDIO_SECONDS:
        raise ValueError("Audio exceeds 30 seconds")

    if audio.dtype == np.int16:
        audio = audio.astype(np.float32) / 32768.0

    elif audio.dtype == np.int32:
        audio = audio.astype(np.float32) / 2147483648.0

    elif audio.dtype == np.uint8:
        audio = (
            audio.astype(np.float32) - 128
        ) / 128

    elif np.issubdtype(audio.dtype, np.floating):
        audio = audio.astype(np.float32)

    else:
        raise ValueError("Unsupported audio format")

    if audio.ndim == 2:
        audio = audio.mean(axis=1)

    if audio.ndim != 1:
        raise ValueError("Invalid audio dimensions")

    if not np.isfinite(audio).all():
        raise ValueError("Invalid audio samples")

    if sample_rate != 16000:

        divisor = gcd(sample_rate, 16000)

        audio = resample_poly(
            audio,
            16000 // divisor,
            sample_rate // divisor,
        )

    return np.ascontiguousarray(
        np.clip(audio, -1, 1),
        dtype=np.float32,
    )


@router.post("/sessions")
def create_voice_session():

    with SESSION_LOCK:

        if len(SESSIONS) >= MAX_SESSIONS:
            raise HTTPException(
                status_code=503,
                detail="Session limit reached",
            )

        agent = VoiceAgent()

        greeting = (
            "Hello, welcome to Nova Business Solutions. "
            "How can I help you today?"
        )

        agent.memory.add_message(
            "assistant",
            greeting,
        )

        session_id = agent.memory.session_id

        SESSIONS[session_id] = agent

    return {
        "session_id": session_id,
        "greeting": greeting,
    }


@router.post("/sessions/{session_id}/audio")
def process_voice_audio(
    session_id: str,
    audio: UploadFile = File(...),
):

    with SESSION_LOCK:
        agent = SESSIONS.get(session_id)

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Voice session not found",
        )

    raw_audio = audio.file.read(MAX_AUDIO_BYTES + 1)

    if len(raw_audio) > MAX_AUDIO_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Audio file too large",
        )

    try:
        samples = decode_wav(raw_audio)

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    with PROCESSING_LOCK:

        if agent.ended:
            raise HTTPException(
                status_code=409,
                detail="Session has ended",
            )

        started = perf_counter()

        transcription = transcribe_array(samples)

        text = transcription["text"].strip()

        result = agent.process_text(text)

        result["metrics"] = {
            "stt_seconds": transcription.get(
                "processing_seconds", 0
            ),
            "agent_seconds": result.get(
                "processing_seconds", 0
            ),
            "response_ready_seconds": round(
                perf_counter() - started, 3
            ),
            "audio_seconds": round(
                len(samples) / 16000, 3
            ),
        }

    return result


@router.delete("/sessions/{session_id}")
def close_voice_session(session_id: str):

    with SESSION_LOCK:
        agent = SESSIONS.pop(session_id, None)

    return {
        "closed": agent is not None,
        "session_id": session_id,
    }