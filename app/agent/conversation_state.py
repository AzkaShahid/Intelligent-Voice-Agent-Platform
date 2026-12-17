from dataclasses import dataclass, asdict


@dataclass
class ConversationState:

    active_workflow: str | None = None

    stage: str = "idle"

    customer_name: str | None = None

    service: str | None = None

    preferred_datetime: str | None = None

    def start_appointment(self):

        self.reset()

        self.active_workflow = "appointment"

        self.stage = "collect_service"

    def reset(self):

        self.active_workflow = None

        self.stage = "idle"

        self.customer_name = None

        self.service = None

        self.preferred_datetime = None

    def export(self):

        return asdict(self)