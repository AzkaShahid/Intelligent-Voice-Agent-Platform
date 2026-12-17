import webrtcvad

from app.config import (
    SAMPLE_RATE,
    FRAME_DURATION_MS,
    VAD_MODE,
)


class VoiceActivityDetector:

    def __init__(
        self,
        sample_rate=SAMPLE_RATE,
        frame_duration_ms=FRAME_DURATION_MS,
        mode=VAD_MODE,
    ):
        if sample_rate not in {
            8000, 16000, 32000, 48000
        }:
            raise ValueError("Unsupported sample rate")

        if frame_duration_ms not in {10, 20, 30}:
            raise ValueError("Invalid frame duration")

        if mode not in {0, 1, 2, 3}:
            raise ValueError("Invalid VAD mode")

        self.sample_rate = sample_rate
        self.frame_duration_ms = frame_duration_ms

        self.frame_samples = (
            sample_rate * frame_duration_ms // 1000
        )

        self.frame_bytes = self.frame_samples * 2

        self.detector = webrtcvad.Vad(mode)

    def is_speech(self, frame: bytes) -> bool:

     if len(frame) != self.frame_bytes:
        raise ValueError(
            f"Expected {self.frame_bytes} bytes, "
            f"received {len(frame)}"
        )

     return self.detector.is_speech(
        frame,
        self.sample_rate,
    )