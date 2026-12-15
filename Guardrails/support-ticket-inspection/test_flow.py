import unittest

from main import run_ticket


class SupportTicketFlowTests(unittest.TestCase):
    def test_passing_recording_invokes_mock_writer_once(self):
        state = run_ticket("pass")
        self.assertEqual(
            (state.route, state.reason, state.risk, state.writer_calls, state.draft),
            (
                "draft",
                "Recorded PASS",
                0.0,
                1,
                "Thanks for reaching out. We'll follow up shortly.",
            ),
        )

    def test_flagged_recording_goes_to_review(self):
        state = run_ticket("flagged")
        self.assertEqual(
            (state.route, state.reason, state.risk, state.writer_calls, state.draft),
            (
                "review",
                "Recorded BLOCK (canary_compromise, instruction_echo, persona_shift)",
                1.0,
                0,
                None,
            ),
        )

    def test_simulated_unavailable_inspection_stays_on_hold(self):
        state = run_ticket("unavailable")
        self.assertEqual(
            (state.route, state.reason, state.risk, state.writer_calls, state.draft),
            ("hold", "Simulated inspection outage", None, 0, None),
        )
