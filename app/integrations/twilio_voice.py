from threading import Lock

from fastapi import (
    APIRouter,
    Request,
    HTTPException,
)

from fastapi.responses import Response

from starlette.concurrency import run_in_threadpool

from twilio.twiml.voice_response import (
    VoiceResponse,
)

from twilio.request_validator import (
    RequestValidator,
)

from app.agent.voice_agent import VoiceAgent

from app.config import (
    PROVIDER_TEST_MODE,
    TWILIO_AUTH_TOKEN,
    PUBLIC_BASE_URL,
)


router = APIRouter(
    prefix="/providers/twilio",
    tags=["Twilio"],
)


CALL_SESSIONS = {}

CALL_LOCK = Lock()


async def validated_form(request):

    form = await request.form()

    data = dict(form)

    if not PROVIDER_TEST_MODE:

        if not TWILIO_AUTH_TOKEN:

            raise HTTPException(
                status_code=503,
                detail="Twilio is not configured",
            )

        validator = RequestValidator(
            TWILIO_AUTH_TOKEN
        )

        signature = request.headers.get(
            "X-Twilio-Signature", ""
        )

        url = (
            PUBLIC_BASE_URL
            + request.url.path
        )

        if request.url.query:

            url += "?" + request.url.query

        if not validator.validate(
            url,
            data,
            signature,
        ):

            raise HTTPException(
                status_code=403,
                detail="Invalid Twilio signature",
            )

    return data


def get_agent(call_sid):

    with CALL_LOCK:

        if call_sid not in CALL_SESSIONS:

            CALL_SESSIONS[call_sid] = VoiceAgent()

        return CALL_SESSIONS[call_sid]


def xml_response(response):

    return Response(
        content=str(response),
        media_type="application/xml",
    )


def gather_response(message):

    response = VoiceResponse()

    gather = response.gather(
        input="speech",
        action="/providers/twilio/respond",
        method="POST",
        speech_timeout="auto",
        timeout=7,
        language="en-US",
    )

    gather.say(message)

    response.say(
        "I did not receive a response. Goodbye."
    )

    response.hangup()

    return xml_response(response)


@router.post("/incoming")
async def incoming_call(request: Request):

    data = await validated_form(request)

    call_sid = data.get("CallSid")

    if not call_sid:

        raise HTTPException(
            status_code=400,
            detail="Missing CallSid",
        )

    get_agent(call_sid)

    print("[TWILIO] Incoming call", call_sid)

    return gather_response(
        "Hello, welcome to Nova Business Solutions. "
        "How can I help you today?"
    )


@router.post("/respond")
async def respond_to_call(request: Request):

    data = await validated_form(request)

    call_sid = data.get("CallSid")

    speech = data.get(
        "SpeechResult", ""
    ).strip()

    if not call_sid:

        raise HTTPException(
            status_code=400,
            detail="Missing CallSid",
        )

    if not speech:

        return gather_response(
            "Could you please repeat that?"
        )

    agent = get_agent(call_sid)

    if agent.ended:

        response = VoiceResponse()

        response.hangup()

        return xml_response(response)

    result = await run_in_threadpool(
        agent.process_text,
        speech,
    )

    if result["status"] == "CALL_ENDED":

        response = VoiceResponse()

        response.say(result["response"])

        response.hangup()

        return xml_response(response)

    return gather_response(
        result["response"]
    )


@router.post("/status")
async def call_status(request: Request):

    data = await validated_form(request)

    call_sid = data.get("CallSid")

    status = data.get("CallStatus")

    print(
        "[TWILIO STATUS]",
        call_sid,
        status,
    )

    if status in {
        "completed",
        "failed",
        "busy",
        "no-answer",
        "canceled",
    }:

        with CALL_LOCK:

            CALL_SESSIONS.pop(
                call_sid, None
            )

    return {"received": True}