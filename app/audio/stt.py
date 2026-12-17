from pathlib import Path
from functools import lru_cache
from time import perf_counter
from math import gcd
from xml.parsers.expat import model

import numpy as np
from scipy.io.wavfile import read
from scipy.signal import resample_poly
import numpy as np
from scipy.io.wavfile import read
from scipy.signal import resample_poly
from math import gcd
from faster_whisper import WhisperModel
from time import perf_counter

import numpy as np

from app.config import (
    WHISPER_MODEL,
    WHISPER_DEVICE,
    WHISPER_COMPUTE_TYPE,
)


@lru_cache(maxsize=1)
def get_whisper_model():
    return WhisperModel(
        WHISPER_MODEL,
        device=WHISPER_DEVICE,
        compute_type=WHISPER_COMPUTE_TYPE,
    )


def load_audio(audio_path: str | Path):
    sample_rate, audio = read(str(audio_path))

    # Normalize PCM audio
    if np.issubdtype(audio.dtype, np.signedinteger):
        audio = audio.astype(np.float32) / (
            -float(np.iinfo(audio.dtype).min)
        )

    elif audio.dtype == np.uint8:
        audio = (audio.astype(np.float32) - 128) / 128

    else:
        audio = audio.astype(np.float32)

    # Convert stereo to mono
    if audio.ndim > 1:
        audio = audio.mean(axis=1)

    # Resample to 16 kHz
    if sample_rate != 16000:
        factor = gcd(sample_rate, 16000)

        audio = resample_poly(
            audio,
            16000 // factor,
            sample_rate // factor,
        )

    audio = np.clip(audio, -1.0, 1.0)

    return np.ascontiguousarray(
        audio, dtype=np.float32
    )

def load_audio_array(audio_path):
    sample_rate, audio = read(str(audio_path))

    # Convert PCM samples into normalized float32
    if audio.dtype == np.int16:
        audio = audio.astype(np.float32) / 32768.0
    elif audio.dtype == np.int32:
        audio = audio.astype(np.float32) / 2147483648.0
    elif audio.dtype == np.uint8:
        audio = (audio.astype(np.float32) - 128) / 128.0
    else:
        audio = audio.astype(np.float32)

    # Convert stereo to mono
    if audio.ndim > 1:
        audio = audio.mean(axis=1)

    # Resample to Whisper's required 16 kHz
    if sample_rate != 16000:
        divisor = gcd(sample_rate, 16000)

        audio = resample_poly(
            audio,
            16000 // divisor,
            sample_rate // divisor,
        )

    return np.ascontiguousarray(
        audio, dtype=np.float32
    )
def transcribe_audio(audio_path: str | Path):
    audio_path = Path(audio_path)

    if not audio_path.exists():
        raise FileNotFoundError(audio_path)

    start = perf_counter()

    model = get_whisper_model()

    # Load audio without PyAV
    audio = load_audio(audio_path)

    audio_array = load_audio_array(audio_path)

    segments, info = model.transcribe(
    audio,
    beam_size=3,
    language="en",
    vad_filter=False,
    temperature=0.0,
    condition_on_previous_text=False,
)

    transcript_segments = []

    for segment in segments:
        transcript_segments.append({
            "start": round(segment.start, 2),
            "end": round(segment.end, 2),
            "text": segment.text.strip(),
        })

    text = " ".join(
        segment["text"]
        for segment in transcript_segments
    ).strip()

    return {
        "text": text,
        "language": info.language,
        "duration": round(info.duration, 2),
        "segments": transcript_segments,
        "processing_seconds": round(
            perf_counter() - start, 3
        ),
    }
    


def transcribe_array(audio: np.ndarray):

    started = perf_counter()

    if audio.size == 0:
        return {
            "text": "",
            "processing_seconds": 0.0,
        }

    model = get_whisper_model()

    segments, info = model.transcribe(
        audio,
        beam_size=3,
        language="en",
        vad_filter=False,
        temperature=0.0,
        condition_on_previous_text=False,
    )

    text = " ".join(
        segment.text.strip()
        for segment in segments
    ).strip()

    return {
        "text": text,
        "language": info.language,
        "processing_seconds": round(
            perf_counter() - started,
            3,
        ),
    }