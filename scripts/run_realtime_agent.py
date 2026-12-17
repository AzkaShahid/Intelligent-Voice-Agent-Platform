import json

from concurrent.futures import ThreadPoolExecutor

from threading import Event

from time import perf_counter

from app.audio.live_recorder import LiveRecorder

from app.audio.audio_buffer import (
    UtteranceBuffer,
    pcm_to_float32,
)
from app.agent.streaming_llm import warmup_llm
from app.audio.stt import (
    transcribe_array,
    get_whisper_model,
)

from app.audio.streaming_tts import StreamingTTS

from app.agent.realtime_agent import RealtimeAgent


def main():

    print("=" * 55)
    print("VOXAI — REAL-TIME VOICE AGENT")
    print("=" * 55)

    print("Loading Whisper...")

    get_whisper_model()
    print("Loading LLM...")
    warmup_llm()

    tts = StreamingTTS()

    agent = RealtimeAgent(tts)

    buffer = UtteranceBuffer()

    executor = ThreadPoolExecutor(
        max_workers=1
    )

    active_cancel = None

    future = None

    pending = None

    ending = False

    def process_audio(
        raw_audio,
        cancel_event,
        generation,
        endpoint_time,
    ):

        if cancel_event.is_set():
            return None

        audio = pcm_to_float32(raw_audio)

        transcription = transcribe_array(audio)

        if cancel_event.is_set():
            return None

        text = transcription["text"]

        if not text.strip():
            return None

        print("\nCustomer:", text)

        result = agent.process(
            text,
            cancel_event,
            generation,
        )

        print("VoxAI:", result["response"])

        print(
            "Status:",
            result["status"],
        )

        print(
            "Metrics:",
            json.dumps(
                {
                    "stt_seconds": transcription[
                        "processing_seconds"
                    ],
                    "agent_seconds": result[
                        "processing_seconds"
                    ],
                    **result["streaming_metrics"],
                    "endpoint_to_result_seconds": round(
                        perf_counter() - endpoint_time,
                        3,
                    ),
                },
                indent=2,
            ),
        )

        return result

    greeting = (
        "Hello, welcome to Nova Business Solutions. "
        "How can I help you today?"
    )

    print("VoxAI:", greeting)

    agent.agent.memory.add_message(
        "assistant",
        greeting,
    )

    try:

        # Complete greeting before opening microphone.
        tts.enqueue(greeting)

        tts.wait_until_finished()

        print("\nListening continuously...")

        with LiveRecorder() as recorder:

            while True:

                if (
                    future is not None
                    and future.done()
                ):

                    result = future.result()

                    future = None

                    if (
                        result is not None
                        and result["status"] == "CALL_ENDED"
                    ):

                        ending = True

                if ending:

                    if not tts.is_busy():
                        break

                    # Do not accept new turns after ending.
                    recorder.read()
                    continue

                if (
                    future is None
                    and pending is not None
                ):

                    future = executor.submit(
                        process_audio,
                        *pending,
                    )

                    pending = None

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

                    print("Speech ended.")

                    if (
                        future is not None
                        or tts.is_busy()
                        or pending is not None
                    ):

                        print(
                            "[BARGE-IN] "
                            "Interrupting previous response"
                        )

                        if active_cancel is not None:
                            active_cancel.set()

                        pending = None

                        tts.interrupt()

                    active_cancel = Event()

                    pending = (
                        event.audio,
                        active_cancel,
                        tts.generation,
                        perf_counter(),
                    )

                elif event.kind == "speech_discarded":

                    print("Short speech discarded.")

                    print(
                        "Dropped audio frames:",
                        recorder.dropped_frames,
                    )

    except KeyboardInterrupt:

        print("\nStopping voice session...")

    finally:

        if active_cancel is not None:
            active_cancel.set()

        tts.close()

        executor.shutdown(
            wait=True,
            cancel_futures=True,
        )

    print("Voice session completed.")


if __name__ == "__main__":
    main()