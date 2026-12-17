from time import perf_counter

from app.agent.streaming_llm import (
    stream_response,
    SentenceBuffer,
)


def main():

    messages = [
        {
            "role": "user",
            "content": (
                "What services do you provide?"
            ),
        }
    ]

    started = perf_counter()

    first_token = None

    sentence_buffer = SentenceBuffer()

    full_response = ""

    for token in stream_response(messages):

        if first_token is None:
            first_token = (
                perf_counter() - started
            )

        print(token, end="", flush=True)

        full_response += token

        for sentence in sentence_buffer.feed(token):
            print(
                "\n[SENTENCE READY]",
                sentence,
            )

    remaining = sentence_buffer.flush()

    if remaining:
        print(
            "\n[SENTENCE READY]",
            remaining,
        )

    print("\n\nFull response:", full_response)

    print(
        "Time to first token:",
        round(first_token or 0, 3),
    )

    print(
        "Total generation:",
        round(
            perf_counter() - started,
            3,
        ),
    )


if __name__ == "__main__":
    main()