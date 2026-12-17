import pytest

from app.agent.memory import ConversationMemory


def test_session_creation():
    memory = ConversationMemory()

    assert memory.session_id
    assert memory.messages == []


def test_add_message():
    memory = ConversationMemory()

    memory.add_message("user", "Hello")

    assert memory.messages[0]["content"] == "Hello"


def test_history_limit():
    memory = ConversationMemory(max_messages=2)

    memory.add_message("user", "First")
    memory.add_message("assistant", "Second")
    memory.add_message("user", "Third")

    history = memory.get_history()

    assert len(history) == 2
    assert history[0]["content"] == "Second"


def test_full_transcript_preserved():
    memory = ConversationMemory(max_messages=1)

    memory.add_message("user", "Hello")
    memory.add_message("assistant", "Hi")

    assert memory.export()["total_messages"] == 2


def test_invalid_role():
    memory = ConversationMemory()

    with pytest.raises(ValueError):
        memory.add_message("invalid", "Hello")


def test_session_isolation():
    first = ConversationMemory()
    second = ConversationMemory()

    first.add_message("user", "Private conversation")

    assert second.messages == []
    assert first.session_id != second.session_id