import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

AUDIO_DIR = BASE_DIR / "data" / "audio"
CONVERSATION_DIR = BASE_DIR / "data" / "conversations"

AUDIO_DIR.mkdir(parents=True, exist_ok=True)
CONVERSATION_DIR.mkdir(parents=True, exist_ok=True)

APP_NAME = os.getenv("APP_NAME", "VoxAI")
BUSINESS_NAME = os.getenv(
    "BUSINESS_NAME", "Nova Business Solutions"
)

OLLAMA_URL = os.getenv(
    "OLLAMA_URL", "http://localhost:11434"
)

LLM_MODEL = os.getenv("LLM_MODEL", "qwen3:1.7b")

WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base.en")
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
WHISPER_COMPUTE_TYPE = os.getenv(
    "WHISPER_COMPUTE_TYPE", "int8"
)

SAMPLE_RATE = int(os.getenv("SAMPLE_RATE", "16000"))
RECORD_SECONDS = int(os.getenv("RECORD_SECONDS", "6"))

TTS_RATE = int(os.getenv("TTS_RATE", "175"))
TTS_VOLUME = float(os.getenv("TTS_VOLUME", "1.0"))

MAX_HISTORY_MESSAGES = int(
    os.getenv("MAX_HISTORY_MESSAGES", "12")
)

VAD_MODE = int(os.getenv("VAD_MODE", "2"))

FRAME_DURATION_MS = int(
    os.getenv("FRAME_DURATION_MS", "30")
)

END_SILENCE_MS = int(
    os.getenv("END_SILENCE_MS", "600")
)

MIN_SPEECH_MS = int(
    os.getenv("MIN_SPEECH_MS", "240")
)

PRE_ROLL_MS = int(
    os.getenv("PRE_ROLL_MS", "300")
)

MAX_UTTERANCE_SECONDS = int(
    os.getenv("MAX_UTTERANCE_SECONDS", "20")
)
START_SPEECH_MS = int(
    os.getenv("START_SPEECH_MS", "240")
)

MIN_AUDIO_RMS = float(
    os.getenv("MIN_AUDIO_RMS", "0.008")
)
N8N_WEBHOOK_URL = os.getenv(
    "N8N_WEBHOOK_URL", ""
)

N8N_WEBHOOK_TIMEOUT = int(
    os.getenv("N8N_WEBHOOK_TIMEOUT", "5")
)

PROVIDER_TEST_MODE = (
    os.getenv("PROVIDER_TEST_MODE", "false").lower()
    == "true"
)

PROVIDER_WEBHOOK_SECRET = os.getenv(
    "PROVIDER_WEBHOOK_SECRET", ""
)

RETELL_API_KEY = os.getenv(
    "RETELL_API_KEY", ""
)

TWILIO_AUTH_TOKEN = os.getenv(
    "TWILIO_AUTH_TOKEN", ""
)

PUBLIC_BASE_URL = os.getenv(
    "PUBLIC_BASE_URL", ""
).rstrip("/")