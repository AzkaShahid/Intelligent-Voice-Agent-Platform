import json
import pytest

from uuid import uuid4

from app.agent.business_workflow import (
    BusinessWorkflow,
)

from app.agent.rules import classify_intent


workflow = BusinessWorkflow(
    session_id=str(uuid4())
)


messages = [
    "I want to book an appointment",
    "AI automation",
    "My name is Alex",
    "Tomorrow at 3 PM",
    "Yes",
    "I want human assistance",
]


for message in messages:

    intent = classify_intent(message)

    result = workflow.handle(
        message,
        intent,
    )

    print("\nCustomer:", message)

    print("Intent:", intent)

    if result:

        print(
            "VoxAI:",
            result["response"],
        )

        print(
            "Status:",
            result["status"],
        )

        print(
            "State:",
            json.dumps(
                result["state"],
                indent=2,
            ),
        )

        if result["event"]:

            print(
                "Business event:",
                json.dumps(
                    result["event"],
                    indent=2,
                ),
            )
from app.agent.business_workflow import (
    is_confirmation,
)


@pytest.mark.parametrize(
    "text",
    [
        "Yes.",
        "I confirm.",
        "Yes, I confirm.",
        "Yes, please proceed.",
        "Go ahead.",
    ],
)
def test_valid_confirmation(text):

    assert is_confirmation(text) is True


@pytest.mark.parametrize(
    "text",
    [
        "No.",
        "Yes, but don't book it.",
        "I cannot confirm.",
        "Yes, I can't phone.",
        "Good.",
        "You.",
        "Maybe.",
    ],
)
def test_invalid_confirmation(text):

    assert is_confirmation(text) is False