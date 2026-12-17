import json
from pathlib import Path
from collections import Counter
from statistics import mean


CONVERSATION_DIR = Path("data/conversations")
EVENT_DIR = Path("data/business_events")


def read_records(directory):
    records = []

    if not directory.exists():
        return records

    for path in directory.glob("*.json"):
        try:
            record = json.loads(
                path.read_text(encoding="utf-8")
            )

            if isinstance(record, dict):
                records.append(record)

        except (OSError, json.JSONDecodeError):
            continue

    return sorted(
        records,
        key=lambda item: item.get("created_at", ""),
        reverse=True,
    )


def get_conversations():
    return read_records(CONVERSATION_DIR)


def get_business_events():
    return read_records(EVENT_DIR)


def get_dashboard_summary():
    conversations = get_conversations()
    events = get_business_events()

    turns = [
        turn
        for conversation in conversations
        for turn in conversation.get("turns", [])
        if isinstance(turn, dict)
    ]

    intents = Counter(
        turn.get("decision", {}).get("intent", "unknown")
        for turn in turns
    )

    statuses = Counter(
        turn.get("status", "unknown")
        for turn in turns
    )

    response_times = [
        turn["processing_seconds"]
        for turn in turns
        if isinstance(
            turn.get("processing_seconds"),
            (int, float),
        )
    ]

    event_types = Counter(
        event.get("event_type", "unknown")
        for event in events
    )

    return {
        "total_conversations": len(conversations),
        "total_turns": len(turns),
        "completed_conversations": sum(
            bool(item.get("ended"))
            for item in conversations
        ),
        "appointment_requests": event_types.get(
            "appointment_requested", 0
        ),
        "human_escalations": event_types.get(
            "human_assistance_requested", 0
        ),
        "total_business_events": len(events),
        "average_agent_seconds": round(
            mean(response_times), 3
        ) if response_times else None,
        "intent_distribution": dict(intents),
        "status_distribution": dict(statuses),
        "event_distribution": dict(event_types),
    }