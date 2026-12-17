from time import perf_counter

import httpx

from app.agent.memory import ConversationMemory
from app.agent.rules import evaluate_request
from app.agent.llm import generate_response
from app.services.conversation_store import (
    save_conversation,
)
from app.agent.business_workflow import (
    BusinessWorkflow,
)
from app.agent.tools import (
    is_time_query,
    get_current_time,
    is_location_query,
    get_company_location,
    is_pricing_query,
    get_pricing_information,
)

class VoiceAgent:

    def __init__(
        self,
        llm=generate_response,
        persist=True,
    ):
        self.memory = ConversationMemory()
        self.workflow = BusinessWorkflow(
            session_id=self.memory.session_id
        )
        self.llm = llm
        self.persist = persist
        self.turns = []
        self.ended = False

    def process_text(self, text: str):
        start = perf_counter()

        if self.ended:
            raise RuntimeError(
                "Conversation has already ended"
            )

        text = text.strip()

        decision = evaluate_request(text)

        if not text:
            return {
                "session_id": self.memory.session_id,
                "transcript": "",
                "response": (
                    "I couldn't hear you clearly. "
                    "Could you please repeat that?"
                ),
                "decision": decision,
                "status": "NO_SPEECH",
                "processing_seconds": round(
                    perf_counter() - start, 3
                ),
            }

        self.memory.add_message("user", text)
        workflow_result = None
        business_event = None

        status = "COMPLETED"

        if decision["end_call"]:
            answer = "Thank you for calling. Goodbye!"
            status = "CALL_ENDED"
            self.ended = True
            self.workflow.state.reset()
        else:
            workflow_result = self.workflow.handle(
                text,
                decision["intent"],
            )

            if workflow_result is not None:
                answer = workflow_result["response"]
                status = workflow_result["status"]
                business_event = workflow_result["event"]
            elif decision["requires_human"]:
                answer = (
                    "I understand your concern. "
                    "Human assistance may be required."
                )
                status = "HUMAN_ASSISTANCE_REQUIRED"
            elif is_time_query(text):
                answer = get_current_time()
                status = "TOOL_EXECUTED"
            elif is_location_query(text):
                answer = get_company_location()
                status = "TOOL_EXECUTED"
            elif is_pricing_query(text):
                answer = get_pricing_information()
                status = "TOOL_EXECUTED"
            else:
                try:
                    answer = self.llm(
                        self.memory.get_history(),
                        decision,
                    )
                    status = "COMPLETED"
                except (
                    httpx.HTTPError,
                    ValueError,
                    KeyError,
                ):
                    answer = (
                        "I'm having trouble processing "
                        "your request. Could you repeat it?"
                    )
                    status = "LLM_FALLBACK"

        self.memory.add_message("assistant", answer)

        result = {
            "session_id": self.memory.session_id,
            "transcript": text,
            "response": answer,
            "decision": decision,
            "status": status,
            "processing_seconds": round(
                perf_counter() - start, 3
            ),
            "business_event": business_event,

"workflow_state": self.workflow.state.export(),
        }

        self.turns.append(result)

        if self.persist:
            conversation = self.memory.export()
            conversation["turns"] = self.turns
            conversation["ended"] = self.ended
            save_conversation(conversation)

        return result