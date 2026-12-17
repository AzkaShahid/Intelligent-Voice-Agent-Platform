from threading import Lock

from app.agent.business_workflow import (
    extract_service,
    is_confirmation,
)

from app.agent.tools import (
    get_current_time,
    get_pricing_information,
)

from app.services.business_actions import (
    create_appointment_request,
    create_escalation_request,
)

from app.services.webhook import (
    dispatch_event_async,
)


TOOL_CACHE = {}

TOOL_LOCK = Lock()


def execute_tool(
    name,
    arguments,
    session_id,
    request_id=None,
):

    cache_key = (
        session_id,
        name,
        request_id,
    )

    with TOOL_LOCK:

        if request_id and cache_key in TOOL_CACHE:

            return TOOL_CACHE[cache_key]

        result = _execute(
            name,
            arguments,
            session_id,
        )

        if request_id:

            TOOL_CACHE[cache_key] = result

        return result


def _execute(name, arguments, session_id):

    if name == "get_business_services":

        return {
            "status": "SUCCESS",
            "response": (
                "We provide AI automation, "
                "software development, "
                "business integration and "
                "technical consulting."
            ),
        }

    if name == "get_current_time":

        return {
            "status": "SUCCESS",
            "response": get_current_time(),
        }

    if name == "get_pricing":

        return {
            "status": "SUCCESS",
            "response": get_pricing_information(),
        }

    if name == "request_appointment":

        customer_name = str(
            arguments.get("customer_name") or ""
        ).strip()

        service = extract_service(
            str(arguments.get("service") or "")
        )

        preferred_datetime = str(
            arguments.get("preferred_datetime") or ""
        ).strip()

        confirmation = str(
            arguments.get("confirmation") or ""
        )

        if not all([
            customer_name,
            service,
            preferred_datetime,
        ]):

            return {
                "status": "MISSING_INFORMATION",
                "response": (
                    "Please provide your name, "
                    "service and preferred date and time."
                ),
            }

        if not is_confirmation(confirmation):

            return {
                "status": "CONFIRMATION_REQUIRED",
                "response": (
                    "Please explicitly confirm "
                    "the appointment request."
                ),
            }

        event = create_appointment_request(
            session_id=session_id,
            customer_name=customer_name,
            service=service,
            preferred_datetime=preferred_datetime,
        )

        dispatch_event_async(event)

        return {
            "status": "APPOINTMENT_REQUESTED",
            "event_id": event["event_id"],
            "response": (
                "Your appointment request is recorded. "
                "Our team must confirm availability."
            ),
        }

    if name == "request_human_assistance":

        reason = str(
            arguments.get("reason")
            or "Customer requested human assistance."
        )

        event = create_escalation_request(
            session_id=session_id,
            reason=reason,
        )

        dispatch_event_async(event)

        return {
            "status": "HUMAN_ASSISTANCE_REQUIRED",
            "event_id": event["event_id"],
            "response": (
                "Your request for human assistance "
                "has been recorded."
            ),
        }

    return {
        "status": "UNKNOWN_TOOL",
        "response": "This action is not supported.",
    }