from queue import Queue, Empty, Full

import sounddevice as sd

from app.audio.vad import VoiceActivityDetector


class LiveRecorder:

    def __init__(self):

        self.vad = VoiceActivityDetector()

        self.queue = Queue(maxsize=100)

        self.stream = None

        self.dropped_frames = 0

    def _callback(
        self,
        indata,
        frames,
        time_info,
        status,
    ):
        if status:
            self.dropped_frames += 1

        try:
            self.queue.put_nowait(bytes(indata))
        except Full:
            self.dropped_frames += 1

    def start(self):

        self.stream = sd.RawInputStream(
            samplerate=self.vad.sample_rate,
            blocksize=self.vad.frame_samples,
            channels=1,
            dtype="int16",
            callback=self._callback,
        )

        self.stream.start()

    def read(self, timeout=0.1):

        try:
            return self.queue.get(
                timeout=timeout
            )
        except Empty:
            return None

    def stop(self):

        if self.stream is not None:
            self.stream.stop()
            self.stream.close()
            self.stream = None

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *args):
        self.stop()