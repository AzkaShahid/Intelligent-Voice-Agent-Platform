import pytest

from app.agent.rules import (
    classify_intent,
    assign_priority,
    requires_human,
    should_end_call,
    evaluate_request,
)


@pytest.mark.parametrize(
    "text,expected",
    [
        (
            "I want to book an appointment",
            "appointment",
        ),
        (
            "What is the price?",
            "sales_inquiry",
        ),
        (
            "I have a complaint",
            "complaint",
        ),
        (
            "I need a human agent",
            "human_transfer",
        ),
        (
            "My software is not working",
            "customer_support",
        ),
        (
            "Cancel my booking",
            "cancellation",
        ),
        ("Hello there", "general"),
        ("", "empty"),
        ("The cost is high", "sales_inquiry"),
        ("I like the coastline", "general"),
    ],
)
def test_classification(text, expected):
    assert classify_intent(text) == expected


@pytest.mark.parametrize(
    "intent,expected",
    [
        ("complaint", "high"),
        ("human_transfer", "high"),
        ("appointment", "medium"),
        ("sales_inquiry", "medium"),
        ("general", "low"),
    ],
)
def test_priority(intent, expected):
    assert assign_priority(intent) == expected


@pytest.mark.parametrize(
    "intent,expected",
    [
        ("complaint", True),
        ("human_transfer", True),
        ("appointment", False),
        ("general", False),
    ],
)
def test_human_requirement(intent, expected):
    assert requires_human(intent) == expected


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Goodbye!", True),
        ("End call", True),
        ("Bye", True),
        ("Hello", False),
        ("I want to say goodbye later", False),
    ],
)
def test_end_call(text, expected):
    assert should_end_call(text) == expected


def test_combined_decision():
    result = evaluate_request(
        "I want to speak to a human agent"
    )

    assert result["priority"] == "high"
    assert result["requires_human"] is True
    assert result["end_call"] is False
    
@pytest.mark.parametrize(
    "text,expected",
    [
        ("Good bye!", True),
        ("Good   bye!", True),
        ("Thank you, goodbye.", True),
        ("Bye-bye!", True),
        ("Okay, bye.", True),
        ("Please hang up.", True),
        ("See you later.", True),
        ("I don't want to say goodbye yet.", False),
        ("How do I end the call?", False),
        ("Don't hang up.", False),
    ],
)
def test_end_call_variations(text, expected):
    assert should_end_call(text) == expected
    
@pytest.mark.parametrize(
    "text",
    [
        "I want human assistance.",
        "I need human support.",
        "Please connect me to an agent.",
        "I want to speak to someone.",
        "Transfer me to a human.",
        "I need human escalation.",
        "Can I talk to a live agent?",
        "I need a human representative.",
    ],
)
def test_extended_human_transfer(text):

    assert classify_intent(text) == "human_transfer"