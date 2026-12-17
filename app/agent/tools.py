import re
from datetime import datetime


def is_time_query(text: str):
    normalized = re.sub(
        r"[^\w\s]", "", text.lower()
    ).strip()

    return normalized in {
        "what time is it",
        "what time it is",
        "what is the time",
        "tell me the time",
        "what is the current time",
        "whats the time",
        "current time",
    }


def get_current_time():
    now = datetime.now().astimezone()

    current_time = now.strftime(
        "%I:%M %p"
    ).lstrip("0")

    return f"The local system time is {current_time}."

def is_location_query(text: str):
    normalized = text.lower()

    phrases = [
        "where is your company",
        "where are you located",
        "where is your office",
        "office address",
        "company address",
        "company location",
        "where are you based",
    ]

    return any(
        phrase in normalized
        for phrase in phrases
    )


def get_company_location():
    return (
        "I don't have our office location available. "
        "Our team can provide that information."
    )


def is_pricing_query(text: str):
    normalized = text.lower()

    return bool(
        re.search(
            r"\b(price|prices|pricing|cost|costs|"
            r"quote|rates|how much)\b",
            normalized,
        )
    )


def get_pricing_information():
    return (
        "I don't have confirmed pricing information. "
        "Which service would you like a quote for?"
    )