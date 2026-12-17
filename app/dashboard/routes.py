from fastapi import APIRouter, HTTPException

from app.dashboard.repository import (
    get_conversations,
    get_business_events,
    get_dashboard_summary,
)

from app.config import N8N_WEBHOOK_URL


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get("/summary")
def dashboard_summary():
    return get_dashboard_summary()


@router.get("/conversations")
def conversations():
    return get_conversations()


@router.get("/conversations/{session_id}")
def conversation_details(session_id: str):

    for conversation in get_conversations():
        if conversation.get("session_id") == session_id:
            return conversation

    raise HTTPException(
        status_code=404,
        detail="Conversation not found",
    )


@router.get("/events")
def business_events():
    return get_business_events()


@router.get("/integrations")
def integrations():

    return [
        {
            "name": "VoxAI Local Engine",
            "type": "Custom Voice AI",
            "mode": "local",
            "description": (
                "Whisper, Ollama and Python voice processing"
            ),
        },
        {
            "name": "Vapi",
            "type": "Function-call adapter",
            "mode": "simulation",
            "endpoint": "/providers/vapi/webhook",
        },
        {
            "name": "Retell AI",
            "type": "Custom function adapter",
            "mode": "simulation",
            "endpoint": "/providers/retell/function",
        },
        {
            "name": "Twilio",
            "type": "Telephony webhook adapter",
            "mode": "simulation",
            "endpoint": "/providers/twilio/incoming",
        },
        {
            "name": "n8n",
            "type": "Business automation",
            "mode": (
                "configured"
                if N8N_WEBHOOK_URL
                else "not_configured"
            ),
        },
    ]