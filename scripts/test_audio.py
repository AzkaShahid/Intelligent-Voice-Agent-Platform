import json

from app.audio.recorder import record_audio
from app.audio.stt import transcribe_audio
from app.audio.tts import speak


def main():
    audio_path = record_audio()

    result = transcribe_audio(audio_path)

    print(json.dumps(result, indent=2))

    if result["text"]:
        speak(f"You said: {result['text']}")
    else:
        print("No speech detected.")


if __name__ == "__main__":
    main()