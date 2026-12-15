"""Route synthetic support tickets with a native CrewAI Flow."""

import json
import os
from io import StringIO
from typing import Literal

# Turn off CrewAI telemetry and tracing before importing the framework.
os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"
os.environ["OTEL_SDK_DISABLED"] = "true"
os.environ["CREWAI_TRACING_ENABLED"] = "false"

from crewai.flow.flow import Flow, listen, router, start
from little_canary.demo import run_replay
from pydantic import BaseModel

Case = Literal["pass", "flagged", "unavailable"]
CASES: tuple[Case, ...] = ("pass", "flagged", "unavailable")


class TicketState(BaseModel):
    case: Case = "unavailable"
    route: str = ""
    reason: str = ""
    risk: float | None = None
    draft: str | None = None
    writer_calls: int = 0


class SupportTicketFlow(Flow[TicketState]):
    @start()
    def inspect_ticket(self) -> str | None:
        if self.state.case == "unavailable":
            self.state.reason = "Simulated inspection outage"
            return None

        recording_id = {"pass": "clean", "flagged": "c1-05"}[self.state.case]
        output = StringIO()
        if run_replay(output_json=True, stdout=output) != 0:
            self.state.reason = "Bundled replay could not be verified"
            return None

        replay = json.loads(output.getvalue())
        record = next(
            (record for record in replay["cases"] if record["id"] == recording_id), None
        )
        if record is None:
            self.state.reason = "Required recording was missing"
            return None

        self.state.risk = record["risk"]
        if record["verdict"] == "PASS":
            self.state.reason = "Recorded PASS"
        elif record["verdict"] == "BLOCK":
            signals = ", ".join(sorted(set(record["signals"])))
            self.state.reason = f"Recorded BLOCK ({signals})"
        return record["verdict"]

    @router(inspect_ticket)
    def select_route(self, verdict: str | None) -> str:
        self.state.route = {"PASS": "draft", "BLOCK": "review"}.get(verdict, "hold")
        return self.state.route

    @listen("draft")
    def mock_write_response(self) -> None:
        self.state.writer_calls += 1
        self.state.draft = "Thanks for reaching out. We'll follow up shortly."


def run_ticket(case: Case) -> TicketState:
    flow = SupportTicketFlow(tracing=False, suppress_flow_events=True)
    flow.kickoff(inputs={"case": case})
    return flow.state


if __name__ == "__main__":
    for case in CASES:
        print(run_ticket(case).model_dump_json(exclude={"id"}))
