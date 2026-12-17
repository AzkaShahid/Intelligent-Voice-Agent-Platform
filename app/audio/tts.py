from time import perf_counter

import pyttsx3

from app.config import TTS_RATE, TTS_VOLUME


def speak(text: str):
    if not text.strip():
        return 0.0

    start = perf_counter()

    engine = pyttsx3.init()

    engine.setProperty("rate", TTS_RATE)
    engine.setProperty("volume", TTS_VOLUME)

    try:
        engine.say(text)
        engine.runAndWait()
    finally:
        engine.stop()

    return round(perf_counter() - start, 3)


def list_voices():
    engine = pyttsx3.init()

    try:
        return [
            {
                "id": voice.id,
                "name": voice.name,
            }
            for voice in engine.getProperty("voices")
        ]
    finally:
        engine.stop()