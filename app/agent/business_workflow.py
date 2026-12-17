import re

from app.agent.conversation_state import (
    ConversationState,
)

from app.services.business_actions import (
    create_appointment_request,
    create_escalation_request,
)

from app.services.webhook import (
    dispatch_event_async,
)


SERVICES = {
    "ai automation": "AI Automation",
    "automation": "AI Automation",
    "software development": "Software Development",
    "software": "Software Development",
    "business integration": "Business Integration",
    "integration": "Business Integration",
    "technical consulting": "Technical Consulting",
    "consulting": "Technical Consulting",
}


def normalize(text):

    text = re.sub(
        r"[^\w\s]",
        " ",
        text.lower(),
    )

    return " ".join(text.split())
CONFIRMATION_PHRASES = {
    "yes",
    "yes please",
    "yes i confirm",
    "i confirm",
    "confirm",
    "confirmed",
    "correct",
    "that is correct",
    "that s correct",
    "yes that is correct",
    "go ahead",
    "yes go ahead",
    "please proceed",
    "yes please proceed",
    "sure",
}


def is_confirmation(text):

    return normalize(text) in CONFIRMATION_PHRASES

def extract_service(text):

    normalized = normalize(text)
    

    for alias in sorted(
        SERVICES,
        key=len,
        reverse=True,
    ):

        if re.search(
            rf"\b{re.escape(alias)}\b",
            normalized,
        ):

            return SERVICES[alias]

    return None


class BusinessWorkflow:

    def __init__(
        self,
        session_id,
        dispatcher=dispatch_event_async,
    ):

        self.session_id = session_id

        self.state = ConversationState()

        self.dispatcher = dispatcher

    def result(
        self,
        response,
        status="WORKFLOW_ACTIVE",
        event=None,
    ):

        return {
            "response": response,
            "status": status,
            "event": event,
            "state": self.state.export(),
        }

    def escalate(self, text):

        event = create_escalation_request(
            session_id=self.session_id,
            reason=text,
        )

        self.state.reset()

        self.dispatcher(event)

        return self.result(
            response=(
                "I've recorded your request "
                "for human assistance."
            ),
            status="HUMAN_ASSISTANCE_REQUIRED",
            event=event,
        )

    def handle(self, text, intent):

        normalized = normalize(text)

        if intent == "human_transfer":

            return self.escalate(text)

        if normalized in {
            "cancel",
            "cancel appointment",
            "cancel the appointment",
            "never mind",
            "forget it",
            "stop booking",
        } and self.state.active_workflow:

            self.state.reset()

            return self.result(
                "Okay, I've cancelled the current request.",
                status="WORKFLOW_CANCELLED",
            )

        if not self.state.active_workflow:

            if intent != "appointment":

                return None

            self.state.start_appointment()

            service = extract_service(text)

            if service:

                self.state.service = service

                self.state.stage = "collect_name"

                return self.result(
                    "Certainly. What is your name?"
                )

            return self.result(
                "Which service would you like "
                "an appointment for?"
            )

        if intent in {
            "sales_inquiry",
            "complaint",
            "customer_support",
        } and not extract_service(text):

            # Allow unrelated requests to reach
            # the existing agent without losing state.

            return None

        if self.state.stage == "collect_service":

            service = extract_service(text)

            if not service:

                return self.result(
                    "Would you prefer AI automation, "
                    "software development, integration "
                    "or consulting?"
                )

            self.state.service = service

            self.state.stage = "collect_name"

            return self.result(
                "Great. What is your name?"
            )

        if self.state.stage == "collect_name":

            name = re.sub(
                r"^(my name is|i am|i'm|this is)\s+",
                "",
                text.strip(),
                flags=re.IGNORECASE,
            ).strip(" .!?")

            if (
                not name
                or len(name.split()) > 5
                or not all(
                    char.isalpha()
                    or char in " -'"
                    for char in name
                )
                or normalize(name) in {
                    "yes",
                    "no",
                    "okay",
                    "thank you",
                    "i don't know",
                }
            ):

                return self.result(
                    "Could you please tell me your name?"
                )

            self.state.customer_name = name

            self.state.stage = "collect_datetime"

            return self.result(
                f"Thank you, {name}. "
                "What date and time would you prefer?"
            )

        if self.state.stage == "collect_datetime":

            if not re.search(
                r"\b(today|tomorrow|monday|tuesday|"
                r"wednesday|thursday|friday|saturday|"
                r"sunday|next|morning|afternoon|"
                r"evening|noon)\b|\d",
                normalized,
            ):

                return self.result(
                    "Please tell me your preferred "
                    "appointment date and time."
                )

            self.state.preferred_datetime = text.strip()

            self.state.stage = "confirm"

            return self.result(
                f"You requested {self.state.service} "
                f"for {self.state.preferred_datetime}. "
                "Please say I confirm to proceed."
            )

        if self.state.stage == "confirm":

            if is_confirmation(text):

                event = create_appointment_request(
                    session_id=self.session_id,
                    customer_name=self.state.customer_name,
                    service=self.state.service,
                    preferred_datetime=self.state.preferred_datetime,
                )

                self.state.reset()

                self.dispatcher(event)

                return self.result(
                    response=(
                        "Your appointment request is recorded. "
                        "Our team will need to confirm availability."
                    ),
                    status="APPOINTMENT_REQUESTED",
                    event=event,
                )

            if normalized in {
                "no",
                "change time",
                "change date",
                "not correct",
            }:

                self.state.stage = "collect_datetime"

                return self.result(
                    "What alternative date and time would you prefer?"
                )

            return self.result(
                "Please say I confirm to proceed, "
                "or change time to reschedule."
            )

        return None