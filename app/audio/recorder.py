from pathlib import Path

import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write

from app.config import (
    AUDIO_DIR,
    SAMPLE_RATE,
    RECORD_SECONDS,
)


def list_audio_devices():
    return sd.query_devices()


def record_audio(
    duration: int = RECORD_SECONDS,
    output_path: Path | None = None,
):
    if duration <= 0:
        raise ValueError("Duration must be positive")

    output_path = output_path or AUDIO_DIR / "input.wav"

    print(f"Listening for {duration} seconds...")

    audio = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
    )

    sd.wait()

    audio = np.clip(audio, -1.0, 1.0)
    pcm_audio = (audio * 32767).astype(np.int16)

    write(str(output_path), SAMPLE_RATE, pcm_audio)

    print("Recording completed.")

    return output_path