from collections import deque
from dataclasses import dataclass
from math import ceil

import numpy as np

from app.config import (
    FRAME_DURATION_MS,
    END_SILENCE_MS,
    MIN_SPEECH_MS,
    PRE_ROLL_MS,
    MAX_UTTERANCE_SECONDS,
)
from app.config import START_SPEECH_MS

@dataclass
class AudioEvent:
    kind: str
    audio: bytes | None = None


class UtteranceBuffer:

    def __init__(
        self,
        frame_ms=FRAME_DURATION_MS,
        silence_ms=END_SILENCE_MS,
        min_speech_ms=MIN_SPEECH_MS,
        pre_roll_ms=PRE_ROLL_MS,
        max_seconds=MAX_UTTERANCE_SECONDS,
        start_speech_ms=START_SPEECH_MS,
    ):
        self.frame_ms = frame_ms

        self.silence_limit = ceil(
            silence_ms / frame_ms
        )

        self.min_speech_frames = ceil(
            min_speech_ms / frame_ms
        )

        self.max_frames = ceil(
            max_seconds * 1000 / frame_ms
        )
        self.start_speech_frames = max(
    1,
    ceil(start_speech_ms / frame_ms)
)

        self.pre_roll = deque(
    maxlen=max(
        self.start_speech_frames,
        ceil(pre_roll_ms / frame_ms)
    )
)

        self.reset()

    def reset(self):
        self.active = False
        self.frames = []
        self.speech_frames = 0
        self.silence_frames = 0
        self.consecutive_speech = 0
        self.pre_roll.clear()

    def feed(
        self,
        frame: bytes,
        is_speech: bool,
    ) -> AudioEvent | None:

        if not self.active:

            self.pre_roll.append(frame)

            if is_speech:
                self.consecutive_speech += 1
            else:
                self.consecutive_speech = 0

            # Require 90 ms of consecutive speech
            if (
    self.consecutive_speech
    >= self.start_speech_frames
):

                self.active = True
                self.frames = list(self.pre_roll)

                self.speech_frames = (
                    self.consecutive_speech
                )

                return AudioEvent(
                    kind="speech_started"
                )

            return None

        self.frames.append(frame)

        if is_speech:
            self.speech_frames += 1
            self.silence_frames = 0
        else:
            self.silence_frames += 1

        endpoint = (
            self.silence_frames >= self.silence_limit
            or len(self.frames) >= self.max_frames
        )

        if not endpoint:
            return None

        valid_speech = (
            self.speech_frames >= self.min_speech_frames
        )

        audio = b"".join(self.frames)

        self.reset()

        if not valid_speech:
            return AudioEvent(kind="speech_discarded")

        return AudioEvent(
            kind="speech_ended",
            audio=audio,
        )


def pcm_to_float32(audio: bytes):

    samples = np.frombuffer(
        audio,
        dtype="<i2",
    )

    return np.ascontiguousarray(
        samples.astype(np.float32) / 32768.0
    )