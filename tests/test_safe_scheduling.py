import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path


RUN_SCRIPT = Path(__file__).resolve().parents[1] / "run.py"


class SafeSchedulingTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def run_scenario(self, *flags):
        return subprocess.run(
            [sys.executable, str(RUN_SCRIPT), "--reset-db", *flags],
            cwd=self.directory,
            capture_output=True,
            text=True,
            check=True,
        ).stdout

    def rows(self, query):
        with closing(sqlite3.connect(self.directory / "study_planning_agent.db")) as db:
            return db.execute(query).fetchall()

    def test_overbooked_schedule_reports_rejection_without_plan_lines(self):
        output = self.run_scenario("--overbooked")
        self.assertIn("STATE -> Completed", output)
        self.assertIn("REFLECTION -> REJECTED", output)
        self.assertIn("RESULT -> NOT APPROVED: duplicate calendar slot detected", output)
        self.assertNotIn("RESULT -> APPROVED", output)
        self.assertNotIn("PLAN ->", output)

    def test_rejection_persists_on_the_request_without_saving_candidate(self):
        self.run_scenario("--overbooked")
        self.assertEqual(
            [("Completed", "Reflection rejected the generated study plan: duplicate calendar slot detected")],
            self.rows(
                "SELECT r.status, m.message FROM planning_requests r "
                "JOIN memory_events m ON m.request_id = r.request_id "
                "WHERE m.message LIKE 'Reflection rejected%'"
            ),
        )
        self.assertEqual([("2 slots returned",)], self.rows("SELECT details FROM tool_calls"))
        self.assertEqual([(3,)], self.rows("SELECT COUNT(*) FROM assignments"))
        self.assertEqual([(0,)], self.rows("SELECT COUNT(*) FROM study_plans"))
        self.assertEqual([(0,)], self.rows("SELECT COUNT(*) FROM plan_items"))
        self.assertEqual([], self.rows("SELECT message FROM memory_events WHERE message LIKE 'Reflection accepted%'"))

    def test_two_assignments_produce_two_distinct_approved_slots(self):
        output = self.run_scenario()
        self.assertIn("REFLECTION -> ACCEPTED", output)
        self.assertIn("RESULT -> APPROVED", output)
        self.assertEqual(2, sum(line.startswith("PLAN ->") for line in output.splitlines()))
        self.assertEqual(
            [(2, 2)],
            self.rows("SELECT COUNT(*), COUNT(DISTINCT scheduled_slot) FROM plan_items"),
        )
        self.assertEqual(
            [(1,)],
            self.rows("SELECT COUNT(*) FROM memory_events WHERE request_id IS NOT NULL AND message LIKE 'Reflection accepted%'"),
        )

    def test_missing_input_skips_calendar_and_review(self):
        output = self.run_scenario("--no-assignments")
        self.assertIn("RESULT -> NO APPROVED PLAN (WaitingForInput)", output)
        self.assertNotIn("REFLECTION ->", output)
        self.assertEqual([("WaitingForInput",)], self.rows("SELECT status FROM planning_requests"))
        self.assertEqual([], self.rows("SELECT status FROM tool_calls"))

    def test_calendar_failure_keeps_the_tool_trace_and_skips_review(self):
        output = self.run_scenario("--calendar-fail")
        self.assertIn("RESULT -> NO APPROVED PLAN (Failed)", output)
        self.assertNotIn("REFLECTION ->", output)
        self.assertEqual([("Failed",)], self.rows("SELECT status FROM planning_requests"))
        self.assertEqual(
            [("FAILED", "Calendar service unavailable")],
            self.rows("SELECT status, details FROM tool_calls"),
        )
        self.assertEqual([(0,)], self.rows("SELECT COUNT(*) FROM study_plans"))
