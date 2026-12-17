import numpy as np

from app.audio.audio_buffer import (
    UtteranceBuffer,
    pcm_to_float32,
)


FRAME = bytes(960)


def create_buffer(**kwargs):

    config = {
        "frame_ms": 30,
        "start_speech_ms": 90,
        "silence_ms": 600,
        "min_speech_ms": 240,
        "pre_roll_ms": 300,
    }

    config.update(kwargs)

    return UtteranceBuffer(**config)


def test_initial_silence():

    buffer = create_buffer()

    assert buffer.feed(FRAME, False) is None


def test_speech_start():

    buffer = create_buffer()

    assert buffer.feed(FRAME, True) is None
    assert buffer.feed(FRAME, True) is None

    event = buffer.feed(FRAME, True)

    assert event is not None
    assert event.kind == "speech_started"


def test_endpoint():

    buffer = create_buffer()

    for _ in range(10):
        buffer.feed(FRAME, True)

    event = None

    for _ in range(20):
        event = buffer.feed(FRAME, False)

    assert event is not None
    assert event.kind == "speech_ended"
    assert event.audio is not None
    assert buffer.active is False


def test_short_noise():

    buffer = create_buffer()

    for _ in range(3):
        buffer.feed(FRAME, True)

    for _ in range(20):
        event = buffer.feed(FRAME, False)

    assert event is not None
    assert event.kind == "speech_discarded"


def test_short_pause():

    buffer = create_buffer()

    for _ in range(10):
        buffer.feed(FRAME, True)

    for _ in range(5):
        assert buffer.feed(FRAME, False) is None

    buffer.feed(FRAME, True)

    assert buffer.active is True


def test_pre_roll():

    buffer = create_buffer()

    for _ in range(7):
        buffer.feed(FRAME, False)

    for _ in range(3):
        buffer.feed(FRAME, True)

    assert len(buffer.frames) == 10


def test_max_duration():

    buffer = create_buffer(
        max_seconds=0.3
    )

    event = None

    for _ in range(10):
        event = buffer.feed(FRAME, True)

    assert event is not None
    assert event.kind == "speech_ended"


def test_pcm_conversion():

    samples = np.array(
        [-32768, 0, 32767],
        dtype="<i2",
    )

    audio = pcm_to_float32(
        samples.tobytes()
    )

    assert audio.dtype == np.float32
    assert audio[0] == -1.0
    assert audio[1] == 0.0
    assert 0.99 < audio[2] < 1.0


def test_strict_speech_confirmation():

    buffer = create_buffer(
        start_speech_ms=240
    )

    for _ in range(7):
        assert buffer.feed(FRAME, True) is None

    event = buffer.feed(FRAME, True)

    assert event is not None
    assert event.kind == "speech_started"


def test_noise_does_not_start_speech():

    buffer = create_buffer(
        start_speech_ms=240
    )

    for _ in range(4):
        assert buffer.feed(FRAME, True) is None

    buffer.feed(FRAME, False)

    assert buffer.active is False


def test_optimized_endpoint():

    buffer = create_buffer(
        start_speech_ms=240,
        silence_ms=800,
        min_speech_ms=300,
    )

    for _ in range(12):
        buffer.feed(FRAME, True)

    for _ in range(26):
        assert buffer.feed(FRAME, False) is None

    event = buffer.feed(FRAME, False)

    assert event is not None
    assert event.kind == "speech_ended"
    assert buffer.active is False