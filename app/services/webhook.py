import httpx

from concurrent.futures import ThreadPoolExecutor

from app.config import (
    N8N_WEBHOOK_URL,
    N8N_WEBHOOK_TIMEOUT,
)


executor = ThreadPoolExecutor(max_workers=2)


def dispatch_event(event):

    if not N8N_WEBHOOK_URL:

        return {
            "status": "NOT_CONFIGURED",
            "event_id": event["event_id"],
        }

    try:

        response = httpx.post(
            N8N_WEBHOOK_URL,
            json=event,
            timeout=N8N_WEBHOOK_TIMEOUT,
        )

        response.raise_for_status()

        return {
            "status": "DELIVERED",
            "event_id": event["event_id"],
            "status_code": response.status_code,
        }

    except httpx.HTTPError as exc:

        return {
            "status": "DELIVERY_FAILED",
            "event_id": event["event_id"],
            "error": str(exc),
        }


def dispatch_event_async(event):

    def deliver():

        result = dispatch_event(event)

        print(
            "[BUSINESS WEBHOOK]",
            result["status"],
            result["event_id"],
            flush=True,
        )

        return result

    return executor.submit(deliver)