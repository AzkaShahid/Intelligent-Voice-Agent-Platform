import hashlib
import json

from fastapi import (
    APIRouter,
    Request,
    HTTPException,
)

from app.integrations.security import (
    require_provider_secret,
)

from app.integrations.shared_tools import (
    execute_tool,
)


router = APIRouter(
    prefix="/providers/retell",
    tags=["Retell AI"],
)


@router.post("/function")
def retell_function(
    payload: dict,
    request: Request,
):

    require_provider_secret(request)

    name = payload.get("name")

    arguments = payload.get("args", {})

    call_id = payload.get(
        "call", {}
    ).get("call_id")

    if not call_id or not name:

        raise HTTPException(
            status_code=400,
            detail="Missing call ID or function name",
        )

    if not isinstance(arguments, dict):

        raise HTTPException(
            status_code=400,
            detail="Invalid function arguments",
        )

    fingerprint = json.dumps(
        {
            "name": name,
            "arguments": arguments,
        },
        sort_keys=True,
    )

    request_id = hashlib.sha256(
        fingerprint.encode()
    ).hexdigest()

    result = execute_tool(
        name=name,
        arguments=arguments,
        session_id=f"retell:{call_id}",
        request_id=request_id,
    )

    return result


@router.post("/webhook")
def retell_webhook(
    payload: dict,
    request: Request,
):

    require_provider_secret(request)

    event = payload.get("event")

    call = payload.get("call", {})

    print(
        "[RETELL]",
        event,
        call.get("call_id"),
        call.get("call_status"),
    )

    return {"received": True}