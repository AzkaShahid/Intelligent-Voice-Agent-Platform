import json
import pytest

from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

from app.services import business_actions

from app.integrations import (
    security,
    shared_tools,
    twilio_voice,
)


@pytest.fixture
def client(tmp_path, monkeypatch):

    monkeypatch.setattr(
        security,
        "PROVIDER_TEST_MODE",
        True,
    )

    monkeypatch.setattr(
        twilio_voice,
        "PROVIDER_TEST_MODE",
        True,
    )

    monkeypatch.setattr(
        business_actions,
        "EVENT_DIR",
        tmp_path,
    )

    monkeypatch.setattr(
        shared_tools,
        "dispatch_event_async",
        lambda event: None,
    )

    shared_tools.TOOL_CACHE.clear()

    twilio_voice.CALL_SESSIONS.clear()

    return TestClient(app)


@pytest.fixture
def appointment():

    return {
        "customer_name": "Alex",
        "service": "AI automation",
        "preferred_datetime": "Tomorrow at 3 PM",
        "confirmation": "Yes, I confirm",
    }


def test_shared_services():

    result = shared_tools.execute_tool(
        "get_business_services",
        {},
        "test-session",
    )

    assert result["status"] == "SUCCESS"


def test_unknown_tool():

    result = shared_tools.execute_tool(
        "unknown",
        {},
        "test-session",
    )

    assert result["status"] == "UNKNOWN_TOOL"


def test_missing_information(client):

    result = shared_tools.execute_tool(
        "request_appointment",
        {},
        "test-session",
    )

    assert (
        result["status"]
        == "MISSING_INFORMATION"
    )


def test_confirmation_required(
    client, appointment
):

    appointment["confirmation"] = "Maybe"

    result = shared_tools.execute_tool(
        "request_appointment",
        appointment,
        "test-session",
    )

    assert (
        result["status"]
        == "CONFIRMATION_REQUIRED"
    )

    assert not list(
        business_actions.EVENT_DIR.glob("*.json")
    )


def test_appointment(client, appointment):

    result = shared_tools.execute_tool(
        "request_appointment",
        appointment,
        "test-session",
    )

    assert (
        result["status"]
        == "APPOINTMENT_REQUESTED"
    )


def test_duplicate_tool(client, appointment):

    first = shared_tools.execute_tool(
        "request_appointment",
        appointment,
        "test-session",
        "request-1",
    )

    second = shared_tools.execute_tool(
        "request_appointment",
        appointment,
        "test-session",
        "request-1",
    )

    assert first == second

    assert len(list(
        business_actions.EVENT_DIR.glob("*.json")
    )) == 1


def test_vapi(client, appointment):

    response = client.post(
        "/providers/vapi/webhook",
        json={
            "message": {
                "type": "tool-calls",
                "call": {"id": "call-1"},
                "toolCallList": [
                    {
                        "id": "tool-1",
                        "function": {
                            "name": "request_appointment",
                            "arguments": appointment,
                        },
                    }
                ],
            }
        },
    )

    assert response.status_code == 200

    result = response.json()["results"][0]

    assert result["toolCallId"] == "tool-1"

    assert (
        json.loads(result["result"])["status"]
        == "APPOINTMENT_REQUESTED"
    )


def test_retell(client, appointment):

    response = client.post(
        "/providers/retell/function",
        json={
            "name": "request_appointment",
            "call": {"call_id": "call-2"},
            "args": appointment,
        },
    )

    assert response.status_code == 200

    assert (
        response.json()["status"]
        == "APPOINTMENT_REQUESTED"
    )


def test_retell_call_event(client):

    response = client.post(
        "/providers/retell/webhook",
        json={
            "event": "call_ended",
            "call": {
                "call_id": "call-2",
                "call_status": "ended",
            },
        },
    )

    assert response.status_code == 200


def test_twilio_incoming(client):

    response = client.post(
        "/providers/twilio/incoming",
        data={"CallSid": "CA123"},
    )

    assert response.status_code == 200

    assert "<Gather" in response.text


def test_twilio_appointment_start(client):

    response = client.post(
        "/providers/twilio/respond",
        data={
            "CallSid": "CA123",
            "SpeechResult": "Book an appointment",
        },
    )

    assert response.status_code == 200

    assert "Which service" in response.text


def test_twilio_goodbye(client):

    response = client.post(
        "/providers/twilio/respond",
        data={
            "CallSid": "CA123",
            "SpeechResult": "Goodbye",
        },
    )

    assert response.status_code == 200

    assert "<Hangup" in response.text


def test_twilio_cleanup(client):

    twilio_voice.get_agent("CA123")

    client.post(
        "/providers/twilio/status",
        data={
            "CallSid": "CA123",
            "CallStatus": "completed",
        },
    )

    assert "CA123" not in twilio_voice.CALL_SESSIONS


def test_unauthorized_provider(
    client, monkeypatch
):

    monkeypatch.setattr(
        security,
        "PROVIDER_TEST_MODE",
        False,
    )

    monkeypatch.setattr(
        security,
        "PROVIDER_WEBHOOK_SECRET",
        "test-secret",
    )

    response = client.post(
        "/providers/vapi/webhook",
        json={},
    )

    assert response.status_code == 401