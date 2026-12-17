import httpx
import pytest

from app.agent.voice_agent import VoiceAgent


def mock_llm(messages, decision):
    return "How can I assist you further?"


def failing_llm(messages, decision):
    raise httpx.ConnectError("Ollama unavailable")


def forbidden_llm(messages, decision):
    raise AssertionError("LLM should not be called")


def test_normal_conversation():
    agent = VoiceAgent(
        llm=mock_llm,
        persist=False,
    )

    result = agent.process_text("Hello")

    assert result["status"] == "COMPLETED"
    assert result["response"]
    assert len(agent.memory.messages) == 2


def test_empty_transcript():
    agent = VoiceAgent(
        llm=forbidden_llm,
        persist=False,
    )

    result = agent.process_text("")

    assert result["status"] == "NO_SPEECH"
    assert agent.memory.messages == []


def test_human_escalation():
    agent = VoiceAgent(
        llm=forbidden_llm,
        persist=False,
    )

    result = agent.process_text(
        "I want a human agent"
    )

    assert (
        result["status"]
        == "HUMAN_ASSISTANCE_REQUIRED"
    )


def test_end_conversation():
    agent = VoiceAgent(
        llm=forbidden_llm,
        persist=False,
    )

    result = agent.process_text("Goodbye")

    assert result["status"] == "CALL_ENDED"
    assert agent.ended is True


def test_closed_session():
    agent = VoiceAgent(
        llm=mock_llm,
        persist=False,
    )

    agent.process_text("Goodbye")

    with pytest.raises(RuntimeError):
        agent.process_text("Hello again")


def test_llm_failure():
    agent = VoiceAgent(
        llm=failing_llm,
        persist=False,
    )

    result = agent.process_text("Hello")

    assert result["status"] == "LLM_FALLBACK"
    assert result["response"]


def test_conversation_context():
    def contextual_llm(messages, decision):
        return messages[0]["content"]

    agent = VoiceAgent(
        llm=contextual_llm,
        persist=False,
    )

    agent.process_text("My name is Alex")

    result = agent.process_text(
        "What is my name?"
    )

    assert result["response"] == "My name is Alex"


def test_turn_metrics():
    agent = VoiceAgent(
        llm=mock_llm,
        persist=False,
    )

    result = agent.process_text("Hello")

    assert result["processing_seconds"] >= 0
    assert len(agent.turns) == 1
    
def test_time_tool_bypasses_llm():
    agent = VoiceAgent(
        llm=forbidden_llm,
        persist=False,
    )

    result = agent.process_text(
        "What time is it?"
    )

    assert result["status"] == "TOOL_EXECUTED"

    assert "local system time" in result["response"]