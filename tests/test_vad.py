import pytest

from app.audio.vad import VoiceActivityDetector


def test_frame_samples():

    vad = VoiceActivityDetector()

    assert vad.frame_samples == 480


def test_frame_bytes():

    vad = VoiceActivityDetector()

    assert vad.frame_bytes == 960


def test_silence():

    vad = VoiceActivityDetector()

    assert vad.is_speech(bytes(960)) is False


def test_invalid_frame():

    vad = VoiceActivityDetector()

    with pytest.raises(ValueError):
        vad.is_speech(bytes(100))


@pytest.mark.parametrize(
    "duration",
    [5, 15, 50],
)
def test_invalid_duration(duration):

    with pytest.raises(ValueError):

        VoiceActivityDetector(
            frame_duration_ms=duration
        )


def test_invalid_sample_rate():

    with pytest.raises(ValueError):

        VoiceActivityDetector(
            sample_rate=44100
        )