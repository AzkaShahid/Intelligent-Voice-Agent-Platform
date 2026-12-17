from uuid import UUID

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.agent.voice_agent import VoiceAgent
from app.config import APP_NAME
from app.realtime.websocket import router

from app.integrations.vapi import (
    router as vapi_router,
)

from app.integrations.retell import (
    router as retell_router,
)

from app.integrations.twilio_voice import (
    router as twilio_router,
)

from fastapi.middleware.cors import CORSMiddleware

from app.dashboard.routes import (
    router as dashboard_router,
)

from app.dashboard.browser_voice import (
    router as browser_voice_router,
)
app = FastAPI(
    title=f"{APP_NAME} Voice Agent API",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard_router)
app.include_router(browser_voice_router)
app.include_router(router)
app.include_router(vapi_router)

app.include_router(retell_router)

app.include_router(twilio_router)

sessions: dict[str, VoiceAgent] = {}


class ConversationRequest(BaseModel):
    session_id: UUID
    text: str = Field(
        min_length=1,
        max_length=2000,
    )


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": APP_NAME,
        "active_sessions": sum(
            not agent.ended
            for agent in sessions.values()
        ),
    }


@app.post("/sessions")
def create_session():
    agent = VoiceAgent()

    session_id = agent.memory.session_id

    sessions[session_id] = agent

    return {
        "session_id": session_id,
        "status": "CREATED",
    }


@app.post("/conversations")
def process_conversation(
    request: ConversationRequest,
):
    session_id = str(request.session_id)

    agent = sessions.get(session_id)

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found",
        )

    if agent.ended:
        raise HTTPException(
            status_code=409,
            detail="Session already ended",
        )

    return agent.process_text(request.text)


@app.get("/sessions/{session_id}")
def get_session(session_id: UUID):
    agent = sessions.get(str(session_id))

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found",
        )

    return {
        **agent.memory.export(),
        "turns": agent.turns,
        "ended": agent.ended,
    }