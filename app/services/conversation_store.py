import json
from uuid import UUID

from app.config import CONVERSATION_DIR


def save_conversation(conversation: dict):
    session_id = str(
        UUID(conversation["session_id"])
    )

    file_path = (
        CONVERSATION_DIR / f"{session_id}.json"
    )

    temp_path = file_path.with_suffix(".tmp")

    temp_path.write_text(
        json.dumps(
            conversation,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    temp_path.replace(file_path)

    return file_path