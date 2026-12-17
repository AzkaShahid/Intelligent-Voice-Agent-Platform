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
    prefix="/providers/vapi",
    tags=["Vapi"],
)


@router.post("/webhook")
def vapi_webhook(
    payload: dict,
    request: Request,
):

    require_provider_secret(request)

    message = payload.get("message", {})

    event_type = message.get("type")

    call_id = message.get(
        "call", {}
    ).get("id")

    if event_type != "tool-calls":

        print("[VAPI]", event_type, call_id)

        return {"received": True}

    if not call_id:

        raise HTTPException(
            status_code=400,
            detail="Missing call ID",
        )

    results = []

    for tool_call in message.get(
        "toolCallList", []
    ):

        tool_id = tool_call.get("id")

        function = tool_call.get(
            "function", {}
        )

        name = function.get("name")

        try:

            arguments = function.get(
                "arguments", {}
            )

            if isinstance(arguments, str):

                arguments = json.loads(arguments)

            if not isinstance(arguments, dict):

                raise ValueError("Invalid arguments")

            if not tool_id:

                raise ValueError("Missing tool call ID")

            result = execute_tool(
                name=name,
                arguments=arguments,
                session_id=f"vapi:{call_id}",
                request_id=tool_id,
            )

            if result["status"] == "UNKNOWN_TOOL":

                results.append({
                    "toolCallId": tool_id,
                    "error": result["response"],
                })

            else:

                results.append({
                    "toolCallId": tool_id,
                    "result": json.dumps(result),
                })

        except (ValueError, TypeError):

            results.append({
                "toolCallId": tool_id,
                "error": "Invalid tool request",
            })

    return {"results": results}