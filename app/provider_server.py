from fastapi import FastAPI

from app.integrations.vapi import router as vapi
from app.integrations.retell import router as retell
from app.integrations.twilio_voice import router as twilio

from app.config import PROVIDER_TEST_MODE


if PROVIDER_TEST_MODE:

    raise RuntimeError(
        "Disable provider test mode before "
        "starting the public integration server."
    )


app = FastAPI(
    title="VoxAI Provider Gateway",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

app.include_router(vapi)

app.include_router(retell)

app.include_router(twilio)