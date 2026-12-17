import json
from time import perf_counter

from app.audio.recorder import record_audio
from app.audio.stt import transcribe_audio
from app.audio.tts import speak
from app.agent.voice_agent import VoiceAgent


def main():
    agent = VoiceAgent()

    print("=" * 55)
    print("VOXAI — INTELLIGENT VOICE AGENT")
    print("=" * 55)

    greeting = (
        "Hello, welcome to Nova Business Solutions. "
        "I'm VoxAI, your AI assistant. "
        "How can I help you today?"
    )

    print(f"\nVoxAI: {greeting}")

    agent.memory.add_message(
        "assistant", greeting
    )

    speak(greeting)

    while True:
        command = input(
            "\nPress Enter to speak or Q to quit: "
        )

        if command.lower() == "q":
            break

        audio_path = record_audio()

        turn_start = perf_counter()

        transcription = transcribe_audio(audio_path)

        print(
            f"\nCustomer: {transcription['text']}"
        )

        result = agent.process_text(
            transcription["text"]
        )

        response_ready_seconds = round(
            perf_counter() - turn_start, 3
        )

        print(f"VoxAI: {result['response']}")

        print(
            "Decision:",
            json.dumps(result["decision"], indent=2)
        )

        tts_seconds = speak(result["response"])

        metrics = {
            "stt_seconds": (
                transcription["processing_seconds"]
            ),
            "agent_seconds": (
                result["processing_seconds"]
            ),
            "response_ready_seconds": (
                response_ready_seconds
            ),
            "tts_playback_seconds": tts_seconds,
            "total_turn_seconds": round(
                perf_counter() - turn_start, 3
            ),
        }

        print(
            "Metrics:",
            json.dumps(metrics, indent=2)
        )

        if result["status"] == "CALL_ENDED":
            break

    print("\nVoice session completed.")


if __name__ == "__main__":
    main()