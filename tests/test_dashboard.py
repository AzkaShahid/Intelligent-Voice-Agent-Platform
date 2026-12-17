import json
from io import BytesIO

import numpy as np

from scipy.io import wavfile
from fastapi.testclient import TestClient

from app.main import app
from app.dashboard import repository
from app.dashboard.browser_voice import decode_wav


client = TestClient(app)


def test_empty_dashboard(monkeypatch, tmp_path):

    monkeypatch.setattr(
        repository,
        "CONVERSATION_DIR",
        tmp_path / "conversations",
    )

    monkeypatch.setattr(
        repository,
        "EVENT_DIR",
        tmp_path / "events",
    )

    result = repository.get_dashboard_summary()

    assert result["total_conversations"] == 0
    assert result["total_business_events"] == 0


def test_event_statistics(monkeypatch, tmp_path):

    monkeypatch.setattr(
        repository,
        "EVENT_DIR",
        tmp_path,
    )

    monkeypatch.setattr(
        repository,
        "CONVERSATION_DIR",
        tmp_path / "conversations",
    )

    event = {
        "event_id": "test-001",
        "event_type": "appointment_requested",
    }

    (tmp_path / "event.json").write_text(
        json.dumps(event),
        encoding="utf-8",
    )

    result = repository.get_dashboard_summary()

    assert result["appointment_requests"] == 1


def test_invalid_json_is_skipped(tmp_path):

    (tmp_path / "invalid.json").write_text(
        "invalid json",
        encoding="utf-8",
    )

    assert repository.read_records(tmp_path) == []


def test_dashboard_summary_endpoint():

    response = client.get("/dashboard/summary")

    assert response.status_code == 200
    assert "total_conversations" in response.json()


def test_integrations_endpoint():

    response = client.get("/dashboard/integrations")

    assert response.status_code == 200

    providers = response.json()

    simulated = [
        provider
        for provider in providers
        if provider["mode"] == "simulation"
    ]

    assert len(simulated) == 3


def test_missing_conversation():

    response = client.get(
        "/dashboard/conversations/not-found"
    )

    assert response.status_code == 404


def test_wav_decoder():

    buffer = BytesIO()

    wavfile.write(
        buffer,
        16000,
        np.zeros(16000, dtype=np.int16),
    )

    audio = decode_wav(buffer.getvalue())

    assert audio.dtype == np.float32
    assert len(audio) == 16000


def test_wav_resampling():

    buffer = BytesIO()

    wavfile.write(
        buffer,
        48000,
        np.zeros(48000, dtype=np.int16),
    )

    audio = decode_wav(buffer.getvalue())

    assert len(audio) == 16000


def test_voice_session_creation():

    response = client.post("/voice/sessions")

    assert response.status_code == 200

    session_id = response.json()["session_id"]

    closed = client.delete(
        f"/voice/sessions/{session_id}"
    )

    assert closed.json()["closed"] is True


def test_missing_voice_session():

    response = client.post(
        "/voice/sessions/not-found/audio",
        files={
            "audio": (
                "test.wav",
                b"invalid",
                "audio/wav",
            )
        },
    )

    assert response.status_code == 404