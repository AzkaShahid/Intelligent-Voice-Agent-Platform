from uuid import uuid4
from datetime import datetime, timezone

from app.config import MAX_HISTORY_MESSAGES


class ConversationMemory:

    def __init__(
        self,
        session_id: str | None = None,
        max_messages: int = MAX_HISTORY_MESSAGES,
    ):
        self.session_id = session_id or str(uuid4())
        self.max_messages = max_messages
        self.messages = []

        self.created_at = datetime.now(
            timezone.utc
        ).isoformat()

    def add_message(self, role: str, content: str):
        if role not in {"user", "assistant"}:
            raise ValueError("Invalid message role")

        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
        })

    def get_history(self):
        return [
            {
                "role": message["role"],
                "content": message["content"],
            }
            for message in self.messages[
                -self.max_messages:
            ]
        ]

    def export(self):
        return {
            "session_id": self.session_id,
            "created_at": self.created_at,
            "total_messages": len(self.messages),
            "messages": self.messages,
        }