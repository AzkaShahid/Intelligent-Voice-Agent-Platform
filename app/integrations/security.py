import secrets

from fastapi import HTTPException, Request

from app.config import (
    PROVIDER_TEST_MODE,
    PROVIDER_WEBHOOK_SECRET,
)


def require_provider_secret(request: Request):

    if PROVIDER_TEST_MODE:
        return

    supplied = request.headers.get(
        "x-voxai-secret", ""
    )

    if (
        not PROVIDER_WEBHOOK_SECRET
        or not secrets.compare_digest(
            supplied,
            PROVIDER_WEBHOOK_SECRET,
        )
    ):

        raise HTTPException(
            status_code=401,
            detail="Unauthorized webhook",
        )