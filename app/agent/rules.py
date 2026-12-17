import re


INTENT_KEYWORDS = {
    "human_transfer": [
    "human agent",
    "real person",
    "speak to a human",
    "talk to a human",
    "talk to a manager",
    "human assistance",
    "human support",
    "human representative",
    "human operator",
    "human escalation",
    "speak to someone",
    "talk to someone",
    "customer representative",
    "live agent",
    "live support",
    "speak to an agent",
    "talk to an agent",
    "connect me to an agent",
    "transfer me to an agent",
    "transfer me to a human",
],
    "complaint": [
        "complaint",
        "terrible service",
        "unhappy",
        "not satisfied",
    ],
    "cancellation": [
        "cancel",
        "cancellation",
    ],
    "appointment": [
        "appointment",
        "book a meeting",
        "schedule a meeting",
        "consultation",
    ],
    "sales_inquiry": [
        "pricing",
        "price",
        "cost",
        "quote",
        "services",
    ],
    "customer_support": [
        "help",
        "support",
        "problem",
        "issue",
        "not working",
    ],
}


def contains_phrase(text: str, phrase: str):
    pattern = rf"\b{re.escape(phrase)}\b"

    return bool(re.search(pattern, text))


def classify_intent(text: str):
    normalized = text.lower().strip()

    if not normalized:
        return "empty"

    for intent, keywords in INTENT_KEYWORDS.items():
        if any(
            contains_phrase(normalized, keyword)
            for keyword in keywords
        ):
            return intent

    return "general"


def assign_priority(intent: str):
    if intent in {"complaint", "human_transfer"}:
        return "high"

    if intent in {
        "appointment",
        "sales_inquiry",
        "cancellation",
        "customer_support",
    }:
        return "medium"

    return "low"


def requires_human(intent: str):
    return intent in {
        "complaint",
        "human_transfer",
    }


def should_end_call(text: str):
    normalized = text.lower().strip()

    # Remove punctuation
    normalized = re.sub(r"[^\w\s]", " ", normalized)

    # Normalize extra whitespace
    normalized = " ".join(normalized.split())

    # Normalize alternative spellings
    normalized = re.sub(
        r"\bgood\s+bye\b",
        "goodbye",
        normalized,
    )

    end_phrases = {
        "goodbye",
        "bye",
        "bye bye",
        "end call",
        "end the call",
        "hang up",
        "please hang up",
        "thank you goodbye",
        "thanks goodbye",
        "thank you bye",
        "okay goodbye",
        "okay bye",
        "goodbye for now",
        "talk to you later",
        "see you later",
    }

    return normalized in end_phrases


def evaluate_request(text: str):
    intent = classify_intent(text)

    return {
        "intent": intent,
        "priority": assign_priority(intent),
        "requires_human": requires_human(intent),
        "end_call": should_end_call(text),
    }