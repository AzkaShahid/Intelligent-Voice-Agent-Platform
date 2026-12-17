from threading import Event
from time import perf_counter

from app.agent.voice_agent import VoiceAgent

from app.agent.streaming_llm import (
    stream_response,
    SentenceBuffer,
)


class RealtimeAgent:

    def __init__(self, tts):

        self.tts = tts

        self.cancel_event = Event()

        self.generation = tts.generation

        self.first_token_seconds = None

        self.first_sentence_seconds = None

        self.stream_used = False

        self.agent = VoiceAgent(
            llm=self._streaming_llm,
            persist=True,
        )

    def _streaming_llm(
        self,
        messages,
        decision,
    ):

        self.stream_used = True

        started = perf_counter()

        sentence_buffer = SentenceBuffer()

        full_response = ""

        for token in stream_response(
            messages,
            decision,
            self.cancel_event,
        ):

            if self.cancel_event.is_set():
                break

            if self.first_token_seconds is None:

                self.first_token_seconds = round(
                    perf_counter() - started,
                    3,
                )

            full_response += token

            for sentence in sentence_buffer.feed(
                token
            ):

                if self.cancel_event.is_set():
                    break

                if self.first_sentence_seconds is None:

                    self.first_sentence_seconds = round(
                        perf_counter() - started,
                        3,
                    )

                self.tts.enqueue(
                    sentence,
                    self.generation,
                )

        if self.cancel_event.is_set():

            return (
                "[Response interrupted by customer]"
            )

        remaining = sentence_buffer.flush()

        if remaining:

            if self.first_sentence_seconds is None:

                self.first_sentence_seconds = round(
                    perf_counter() - started,
                    3,
                )

            self.tts.enqueue(
                remaining,
                self.generation,
            )

        if not full_response.strip():
            raise ValueError("Empty LLM response")

        return full_response.strip()

    def process(
        self,
        text,
        cancel_event,
        generation,
    ):

        self.cancel_event = cancel_event

        self.generation = generation

        self.first_token_seconds = None

        self.first_sentence_seconds = None

        self.stream_used = False

        result = self.agent.process_text(text)

        if self.cancel_event.is_set():

            result["status"] = "INTERRUPTED"

        elif (
            not self.stream_used
            or result["status"] == "LLM_FALLBACK"
        ):

            if result["status"] == "LLM_FALLBACK":

                self.generation = self.tts.interrupt()

            self.tts.enqueue(
                result["response"],
                self.generation,
            )

        result["streaming_metrics"] = {
            "first_token_seconds": (
                self.first_token_seconds
            ),
            "first_sentence_seconds": (
                self.first_sentence_seconds
            ),
        }

        return result