import json

from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4


EVENT_DIR = Path("data/business_events")

EVENT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def create_business_event(
    event_type,
    session_id,
    payload,
):

    event = {
        "event_id": str(uuid4()),
        "event_type": event_type,
        "session_id": session_id,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "status": "pending",
        "payload": payload,
    }

    path = EVENT_DIR / (
        event["event_id"] + ".json"
    )

    temp_path = path.with_suffix(".tmp")

    temp_path.write_text(
        json.dumps(event, indent=2),
        encoding="utf-8",
    )

    temp_path.replace(path)

    return event


def create_appointment_request(
    session_id,
    customer_name,
    service,
    preferred_datetime,
):

    return create_business_event(
        event_type="appointment_requested",
        session_id=session_id,
        payload={
            "customer_name": customer_name,
            "service": service,
            "preferred_datetime": preferred_datetime,
        },
    )


def create_escalation_request(
    session_id,
    reason,
):

    return create_business_event(
        event_type="human_assistance_requested",
        session_id=session_id,
        payload={
            "reason": reason,
        },
    )