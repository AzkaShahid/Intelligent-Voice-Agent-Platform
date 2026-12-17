# VoxAI — Intelligent Voice Agent & Business Automation Platform

A local-first conversational voice AI platform combining speech recognition, LLM orchestration, real-time audio processing, deterministic business workflows and provider-compatible integrations.

## Key Features

- Custom voice agent powered by Whisper and Ollama
- Voice Activity Detection (VAD) and automatic speech endpoint detection
- Streaming LLM responses, queued speech synthesis and interruption handling
- WebSocket-based audio transport and transcription
- Browser-based voice studio with microphone input and speech playback
- Multi-turn conversation memory and state management
- Deterministic appointment requests and human escalation
- Shared business tools and webhook idempotency
- Vapi, Retell AI and Twilio webhook adapters
- n8n business automation integration
- Conversation history, business events and latency analytics

## System Architecture

```text
Microphone / React Voice Studio
              |
     Audio Processing / STT
              |
       Voice Agent Engine
        /             \
   Ollama LLM     Python Rules
        \             /
       Business Workflows
              |
     Event Storage + n8n

Vapi / Retell AI / Twilio
              |
      Provider Adapters
              |
     Shared Business Tools
```

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI, REST APIs, WebSockets |
| LLM | Ollama, Qwen3 |
| Speech Recognition | Faster-Whisper |
| Speech Synthesis | pyttsx3, Web Speech API |
| Audio Processing | WebRTC VAD, NumPy, SciPy, SoundDevice |
| Voice Integrations | Vapi, Retell AI, Twilio |
| Automation | n8n |
| Persistence | Local JSON |
| Testing | Pytest, HTTPX |

## Screenshots

### Voice Intelligence Studio

![Voice Studio](screenshots/voice-studio.png)

### Live Conversation & Performance Metrics

![Live Conversation](screenshots/live-conversation.png)

### Conversation History

![Conversation History](screenshots/conversations.png)

### Business Automation

![Business Actions](screenshots/business-actions.png)

### Provider Integration Hub

![Integrations](screenshots/integrations.png)

### n8n Workflow

![Automation](screenshots/n8n-workflow.png)

## Getting Started

### Backend

```bash
python -m venv .venv
```

Activate the virtual environment and install dependencies:

```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and configure the local environment.

Ensure Ollama is running with the configured model.

```bash
ollama pull qwen3:1.7b
python -m uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

API documentation: http://localhost:8000/docs

### Continuous Local Voice Agent

```bash
python -m scripts.run_realtime_agent
```

### Provider Simulation

With the backend running in local test mode:

```bash
python -m scripts.test_providers
```

### Automated Testing

```bash
python -m pytest tests -q
```

## Integration Scope

The custom voice engine runs locally. Vapi, Retell AI and Twilio adapters are verified through simulated webhook requests rather than live commercial calls.

The browser voice interface supports turn-based conversations, while the Python voice engine supports continuous microphone processing and interruption handling.

Appointment requests are recorded for human confirmation rather than automatically booking calendar appointments.

The application is a local development prototype and is not intended for public deployment without additional authentication, security and persistent session management.

## Author

Azka Shahid — AI & Full-Stack Developer
