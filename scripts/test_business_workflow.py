import pytest

from uuid import uuid4

from app.agent.business_workflow import (
    BusinessWorkflow,
    extract_service,
)

from app.services import business_actions


@pytest.fixture
def workflow(tmp_path, monkeypatch):

    monkeypatch.setattr(
        business_actions,
        "EVENT_DIR",
        tmp_path,
    )

    return BusinessWorkflow(
        session_id=str(uuid4()),
        dispatcher=lambda event: None,
    )


def prepare_confirmation(workflow):

    workflow.handle(
        "Book an appointment",
        "appointment",
    )

    workflow.handle(
        "AI automation",
        "general",
    )

    workflow.handle(
        "Alex",
        "general",
    )

    workflow.handle(
        "Tomorrow at 3 PM",
        "general",
    )


@pytest.mark.parametrize(
    "text, expected",
    [
        ("AI automation", "AI Automation"),
        ("Software development", "Software Development"),
        ("Business integration", "Business Integration"),
        ("Technical consulting", "Technical Consulting"),
        ("Something else", None),
    ],
)
def test_extract_service(text, expected):

    assert extract_service(text) == expected


def test_start_appointment(workflow):

    result = workflow.handle(
        "Book an appointment",
        "appointment",
    )

    assert result["state"]["stage"] == "collect_service"


def test_service_in_initial_request(workflow):

    result = workflow.handle(
        "Book an AI automation appointment",
        "appointment",
    )

    assert result["state"]["service"] == "AI Automation"

    assert result["state"]["stage"] == "collect_name"


def test_collect_service(workflow):

    workflow.handle(
        "Book an appointment",
        "appointment",
    )

    result = workflow.handle(
        "AI automation",
        "general",
    )

    assert result["state"]["stage"] == "collect_name"


def test_collect_name(workflow):

    workflow.handle(
        "Book an AI automation appointment",
        "appointment",
    )

    result = workflow.handle(
        "My name is Alex",
        "general",
    )

    assert result["state"]["customer_name"] == "Alex"

    assert result["state"]["stage"] == "collect_datetime"


def test_collect_datetime(workflow):

    prepare_confirmation(workflow)

    assert workflow.state.stage == "confirm"

    assert (
        workflow.state.preferred_datetime
        == "Tomorrow at 3 PM"
    )


def test_no_event_before_confirmation(workflow):

    prepare_confirmation(workflow)

    assert list(
        business_actions.EVENT_DIR.glob("*.json")
    ) == []


def test_confirm_appointment(workflow):

    prepare_confirmation(workflow)

    result = workflow.handle(
        "Yes",
        "general",
    )

    assert result["status"] == "APPOINTMENT_REQUESTED"

    assert (
        result["event"]["event_type"]
        == "appointment_requested"
    )

    assert result["event"]["status"] == "pending"

    assert result["state"]["stage"] == "idle"


def test_event_persistence(workflow):

    prepare_confirmation(workflow)

    workflow.handle(
        "Yes",
        "general",
    )

    files = list(
        business_actions.EVENT_DIR.glob("*.json")
    )

    assert len(files) == 1


def test_change_datetime(workflow):

    prepare_confirmation(workflow)

    result = workflow.handle(
        "No",
        "general",
    )

    assert result["state"]["stage"] == "collect_datetime"


def test_cancel_workflow(workflow):

    prepare_confirmation(workflow)

    result = workflow.handle(
        "Cancel",
        "cancellation",
    )

    assert result["status"] == "WORKFLOW_CANCELLED"

    assert result["state"]["stage"] == "idle"


def test_human_escalation(workflow):

    result = workflow.handle(
        "I want human assistance",
        "human_transfer",
    )

    assert result["status"] == "HUMAN_ASSISTANCE_REQUIRED"

    assert (
        result["event"]["event_type"]
        == "human_assistance_requested"
    )


def test_unrelated_request(workflow):

    assert workflow.handle(
        "Hello",
        "general",
    ) is None


def test_duplicate_confirmation(workflow):

    prepare_confirmation(workflow)

    workflow.handle("Yes", "general")

    result = workflow.handle("Yes", "general")

    assert result is None

    assert len(
        list(
            business_actions.EVENT_DIR.glob("*.json")
        )
    ) == 1
    
def test_extended_confirmation(workflow):

    workflow.handle(
        "Book an appointment",
        "appointment",
    )

    workflow.handle(
        "AI automation",
        "general",
    )

    workflow.handle(
        "My name is Alex",
        "general",
    )

    workflow.handle(
        "Tomorrow at 3 PM",
        "general",
    )

    result = workflow.handle(
        "Yes, I confirm",
        "general",
    )

    assert result["status"] == "APPOINTMENT_REQUESTED"

    assert result["event"] is not None

    assert workflow.state.stage == "idle"