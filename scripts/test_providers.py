import json
import httpx

from uuid import uuid4


BASE_URL = "http://localhost:8000"

RUN_ID = str(uuid4())


appointment = {
    "customer_name": "Alex",
    "service": "AI automation",
    "preferred_datetime": "Tomorrow at 3 PM",
    "confirmation": "Yes, I confirm",
}


def test_vapi():

    payload = {
        "message": {
            "type": "tool-calls",
            "call": {
                "id": f"vapi-{RUN_ID}"
            },
            "toolCallList": [
                {
                    "id": f"tool-{RUN_ID}",
                    "type": "function",
                    "function": {
                        "name": "request_appointment",
                        "arguments": appointment,
                    },
                }
            ],
        }
    }

    response = httpx.post(
        f"{BASE_URL}/providers/vapi/webhook",
        json=payload,
        timeout=20,
    )

    response.raise_for_status()

    print("\n=== VAPI ===")

    print(
        json.dumps(
            response.json(),
            indent=2,
        )
    )


def test_retell():

    payload = {
        "name": "request_appointment",
        "call": {
            "call_id": f"retell-{RUN_ID}"
        },
        "args": appointment,
    }

    response = httpx.post(
        f"{BASE_URL}/providers/retell/function",
        json=payload,
        timeout=20,
    )

    response.raise_for_status()

    print("\n=== RETELL ===")

    print(
        json.dumps(
            response.json(),
            indent=2,
        )
    )


def test_twilio():

    call_sid = f"CA{uuid4().hex}"

    response = httpx.post(
        f"{BASE_URL}/providers/twilio/incoming",
        data={
            "CallSid": call_sid,
            "CallStatus": "ringing",
        },
    )

    response.raise_for_status()

    print("\n=== TWILIO INCOMING ===")

    print(response.text)

    messages = [
        "I want to book an appointment",
        "AI automation",
        "My name is Alex",
        "Tomorrow at 3 PM",
        "Yes, I confirm",
        "Goodbye",
    ]

    for message in messages:

        response = httpx.post(
            f"{BASE_URL}/providers/twilio/respond",
            data={
                "CallSid": call_sid,
                "SpeechResult": message,
            },
            timeout=30,
        )

        response.raise_for_status()

        print("\nCustomer:", message)

        print("TwiML:", response.text)

    httpx.post(
        f"{BASE_URL}/providers/twilio/status",
        data={
            "CallSid": call_sid,
            "CallStatus": "completed",
        },
    ).raise_for_status()


if __name__ == "__main__":

    test_vapi()

    test_retell()

    test_twilio()