from time import perf_counter

from app.audio.live_recorder import LiveRecorder

from app.audio.audio_buffer import (
    UtteranceBuffer,
    pcm_to_float32,
)

from app.audio.stt import (
    get_whisper_model,
    transcribe_array,
)


def main():

    print("Loading Whisper...")
    get_whisper_model()

    buffer = UtteranceBuffer()

    print("Speak naturally. Ctrl+C to stop.")

    try:
        with LiveRecorder() as recorder:

            while True:

                frame = recorder.read()

                if frame is None:
                    continue

                speech = recorder.vad.is_speech(
                    frame
                )

                event = buffer.feed(
                    frame,
                    speech,
                )

                if event is None:
                    continue

                if event.kind == "speech_started":
                    print("\nSpeech detected...")

                elif event.kind == "speech_ended":

                    started = perf_counter()

                    audio = pcm_to_float32(
                        event.audio
                    )

                    result = transcribe_array(audio)

                    print("Speech ended.")
                    print("Transcript:", result["text"])

                    print(
                        "Audio duration:",
                        round(len(audio) / 16000, 3),
                        "seconds",
                    )

                    print(
                        "STT latency:",
                        round(
                            perf_counter() - started,
                            3,
                        ),
                    )

                elif event.kind == "speech_discarded":
                    print("Short noise discarded.")

    except KeyboardInterrupt:
        print("\nListening stopped.")


if __name__ == "__main__":
    main()