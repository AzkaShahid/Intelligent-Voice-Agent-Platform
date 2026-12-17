import subprocess
import sys

from queue import Queue, Empty

from threading import (
    Thread,
    Event,
    Lock,
)


class StreamingTTS:

    def __init__(self):

        self.queue = Queue()

        self.closed = Event()

        self.lock = Lock()

        self.process = None

        self.generation = 0

        self.worker = Thread(
            target=self._run,
            daemon=True,
        )

        self.worker.start()

    def enqueue(
        self,
        text,
        generation=None,
    ):

        text = text.strip()

        if not text:
            return

        with self.lock:

            if generation is None:
                generation = self.generation

            if generation != self.generation:
                return

            self.queue.put(
                (generation, text)
            )

    def _run(self):

        while not self.closed.is_set():

            try:
                generation, text = self.queue.get(
                    timeout=0.1
                )
            except Empty:
                continue

            process = None

            try:
                with self.lock:

                    if generation != self.generation:
                        continue

                    print(f"[TTS] Starting: {text}", flush=True)

                    process = subprocess.Popen(
                        [
                            sys.executable,
                            "-m",
                            "app.audio.tts_worker",
                            text,
                        ],
                    )

                    self.process = process

                process.wait()
                print(
    f"[TTS] Finished. Exit code: {process.returncode}",
    flush=True,
)

                if (
                    process.returncode != 0
                    and generation == self.generation
                ):
                    print("TTS playback failed.")

            except OSError as error:
                print("TTS error:", error)

            finally:

                with self.lock:
                    if self.process is process:
                        self.process = None

                self.queue.task_done()

    def is_busy(self):

        with self.lock:

            return (
                self.process is not None
                or self.queue.unfinished_tasks > 0
            )

    def interrupt(self):

        with self.lock:

            self.generation += 1

            while True:

                try:
                    self.queue.get_nowait()
                    self.queue.task_done()
                except Empty:
                    break

            if (
                self.process is not None
                and self.process.poll() is None
            ):
                try:
                    self.process.terminate()
                except OSError:
                    pass

            return self.generation

    def wait_until_finished(self):
        self.queue.join()

    def close(self):

        self.closed.set()

        self.interrupt()

        self.worker.join(timeout=3)