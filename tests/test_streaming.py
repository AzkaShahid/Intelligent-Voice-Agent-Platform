from threading import Event

import httpx

from app.agent.streaming_llm import (
    SentenceBuffer,
    stream_response,
)


def test_partial_sentence():

    buffer = SentenceBuffer()

    assert buffer.feed("Hello") == []


def test_complete_sentence():

    buffer = SentenceBuffer()

    result = buffer.feed("Hello there. ")

    assert result == ["Hello there."]


def test_multiple_sentences():

    buffer = SentenceBuffer()

    result = buffer.feed(
        "Hello. How are you? "
    )

    assert result == [
        "Hello.",
        "How are you?",
    ]


def test_sentence_across_tokens():

    buffer = SentenceBuffer()

    buffer.feed("How can")

    result = buffer.feed(" I help? ")

    assert result == ["How can I help?"]


def test_flush():

    buffer = SentenceBuffer()

    buffer.feed("Final incomplete sentence")

    assert (
        buffer.flush()
        == "Final incomplete sentence"
    )

    assert buffer.pending == ""


def test_empty_flush():

    buffer = SentenceBuffer()

    assert buffer.flush() == ""


def test_streaming_response(monkeypatch):

    original_client = httpx.Client

    def handler(request):

        return httpx.Response(
            200,
            text=(
                '{"message":{"content":"Hello"},'
                '"done":false}\n'
                '{"message":{"content":" world"},'
                '"done":true}\n'
            ),
        )

    def fake_client(*args, **kwargs):

        return original_client(
            transport=httpx.MockTransport(handler)
        )

    monkeypatch.setattr(
        httpx,
        "Client",
        fake_client,
    )

    result = list(
        stream_response([])
    )

    assert result == ["Hello", " world"]


def test_streaming_cancellation(monkeypatch):

    original_client = httpx.Client

    def handler(request):

        return httpx.Response(
            200,
            text=(
                '{"message":{"content":"Hello"},'
                '"done":false}\n'
                '{"message":{"content":" world"},'
                '"done":true}\n'
            ),
        )

    monkeypatch.setattr(
        httpx,
        "Client",
        lambda **kwargs: original_client(
            transport=httpx.MockTransport(handler)
        ),
    )

    cancel = Event()

    generator = stream_response(
        [],
        cancel_event=cancel,
    )

    assert next(generator) == "Hello"

    cancel.set()

    assert list(generator) == []
    
def test_immediate_sentence_emission():

    buffer = SentenceBuffer()

    assert buffer.feed("Hello.") == ["Hello."]


def test_long_response_chunking():

    buffer = SentenceBuffer()

    result = buffer.feed(
        "one two three four five six seven "
        "eight nine ten eleven twelve thirteen "
        "fourteen"
    )

    assert len(result) == 1

    assert buffer.flush() == "fourteen"