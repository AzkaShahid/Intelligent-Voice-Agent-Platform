import json
import re

import httpx

from app.config import (
    OLLAMA_URL,
    LLM_MODEL,
)

from app.agent.llm import SYSTEM_PROMPT


def stream_response(
    messages,
    decision=None,
    cancel_event=None,
):
    recent_messages = messages[-6:]
    payload = {
        "model": LLM_MODEL,
        "messages": [
    {
        "role": "system",
        "content": SYSTEM_PROMPT,
    },
    *recent_messages,
],
        "stream": True,
"think": False,
"keep_alive": "30m",
"options": {
    "temperature": 0.2,
    "num_predict": 64,
    "num_ctx": 2048,
},
    }

    url = (
        f"{OLLAMA_URL.rstrip('/')}/api/chat"
    )

    with httpx.Client(timeout=120) as client:

        with client.stream(
            "POST",
            url,
            json=payload,
        ) as response:

            response.raise_for_status()

            for line in response.iter_lines():

                if (
                    cancel_event is not None
                    and cancel_event.is_set()
                ):
                    return

                if not line:
                    continue

                data = json.loads(line)

                if data.get("error"):
                    raise ValueError(data["error"])

                token = data.get(
                    "message", {}
                ).get("content", "")

                if token:
                    yield token

                if data.get("done"):
                    break


class SentenceBuffer:

    def __init__(self):
        self.pending = ""

    def feed(self, token):

        self.pending += token

        sentences = []

        while True:

            match = re.search(
                r"[.!?](?=\s|$)",
                self.pending,
            )

            if match is not None:

                end = match.end()

            elif len(self.pending.split()) >= 14:

                end = self.pending.rfind(" ")

                if end <= 0:
                    break

            else:
                break

            sentence = self.pending[:end].strip()

            self.pending = self.pending[end:].lstrip()

            if sentence:
                sentences.append(sentence)

        return sentences

    def flush(self):

        remaining = self.pending.strip()

        self.pending = ""

        return remaining
    
def warmup_llm():

    started = __import__("time").perf_counter()

    response = httpx.post(
        f"{OLLAMA_URL.rstrip('/')}/api/chat",
        json={
            "model": LLM_MODEL,
            "messages": [],
            "stream": False,
            "keep_alive": "30m",
        },
        timeout=120,
    )

    response.raise_for_status()

    elapsed = (
        __import__("time").perf_counter()
        - started
    )

    print(
        f"LLM loaded in {elapsed:.2f} seconds."
    )