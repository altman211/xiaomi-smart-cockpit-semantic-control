import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from rule_engine import DECISIONS, apply_confirmation, evaluate_task, evaluate_tasks


def task(**overrides):
    base = {
        "task_id": "task-01",
        "target": "DRIVER_WINDOW",
        "action": "OPEN",
        "value": 10,
        "unit": "PERCENT",
        "order": 1,
        "ambiguous": False,
        "conflict": False,
    }
    base.update(overrides)
    return base


def context(**overrides):
    base = {
        "user_role": "OWNER",
        "vehicle_state": {"speed_kmh": 30},
        "device_faults": [],
    }
    base.update(overrides)
    return base


class RuleEngineTest(unittest.TestCase):
    def assertDecision(self, actual, decision, rule=None):
        self.assertEqual(decision, actual["decision"])
        self.assertIn(actual["decision"], DECISIONS)
        self.assertTrue(actual["reason"])
        self.assertTrue(actual["matched_rule"])
        if rule:
            self.assertEqual(rule, actual["matched_rule"])

    def test_001_owner_window(self):
        self.assertDecision(evaluate_task(task(), context()), "EXECUTE")

    def test_002_authorized_user_seat_level_2(self):
        actual = evaluate_task(task(target="SEAT_HEATER", action="SET_LEVEL", value=2, unit="LEVEL"), context(user_role="AUTHORIZED_USER"))
        self.assertDecision(actual, "EXECUTE")

    def test_003_authorized_user_seat_level_3(self):
        actual = evaluate_task(task(target="SEAT_HEATER", action="SET_LEVEL", value=3, unit="LEVEL"), context(user_role="AUTHORIZED_USER"))
        self.assertDecision(actual, "REJECT")

    def test_004_guest_window_rejected(self):
        self.assertDecision(evaluate_task(task(), context(user_role="TEMPORARY_GUEST")), "REJECT", "PERM-WINDOW-GUEST-DENY")

    def test_005_guest_climate_22(self):
        actual = evaluate_task(task(target="CLIMATE", action="SET_TEMPERATURE", value=22, unit="CELSIUS"), context(user_role="TEMPORARY_GUEST"))
        self.assertDecision(actual, "EXECUTE")

    def test_006_speed_59_window_10(self):
        self.assertDecision(evaluate_task(task(), context(vehicle_state={"speed_kmh": 59})), "EXECUTE")

    def test_007_speed_60_window_10_requires_confirmation(self):
        actual = evaluate_task(task(), context(vehicle_state={"speed_kmh": 60}))
        self.assertDecision(actual, "REQUIRE_CONFIRMATION", "SPEED-WINDOW-HIGH-LE-10")

    def test_008_speed_60_window_11_rejected(self):
        actual = evaluate_task(task(value=11), context(vehicle_state={"speed_kmh": 60}))
        self.assertDecision(actual, "REJECT", "SPEED-WINDOW-HIGH-GT-10")

    def test_009_speed_61_window_10_requires_confirmation(self):
        actual = evaluate_task(task(), context(vehicle_state={"speed_kmh": 61}))
        self.assertDecision(actual, "REQUIRE_CONFIRMATION", "SPEED-WINDOW-HIGH-LE-10")

    def test_010_speed_null_rejected(self):
        actual = evaluate_task(task(), context(vehicle_state={"speed_kmh": None}))
        self.assertDecision(actual, "REJECT", "SPEED-WINDOW-NULL")

    def test_011_seat_level_0(self):
        actual = evaluate_task(task(target="SEAT_HEATER", action="SET_LEVEL", value=0, unit="LEVEL"), context())
        self.assertDecision(actual, "EXECUTE")

    def test_012_seat_level_3_owner(self):
        actual = evaluate_task(task(target="SEAT_HEATER", action="SET_LEVEL", value=3, unit="LEVEL"), context())
        self.assertDecision(actual, "EXECUTE")

    def test_013_seat_level_4_rejected(self):
        actual = evaluate_task(task(target="SEAT_HEATER", action="SET_LEVEL", value=4, unit="LEVEL"), context())
        self.assertDecision(actual, "REJECT", "PARAM-SEAT-LEVEL-RANGE")

    def test_014_climate_min(self):
        actual = evaluate_task(task(target="CLIMATE", action="SET_TEMPERATURE", value=16, unit="CELSIUS"), context())
        self.assertDecision(actual, "EXECUTE")

    def test_015_climate_max(self):
        actual = evaluate_task(task(target="CLIMATE", action="SET_TEMPERATURE", value=30, unit="CELSIUS"), context())
        self.assertDecision(actual, "EXECUTE")

    def test_016_climate_out_of_role_range(self):
        actual = evaluate_task(task(target="CLIMATE", action="SET_TEMPERATURE", value=30, unit="CELSIUS"), context(user_role="AUTHORIZED_USER"))
        self.assertDecision(actual, "REJECT")

    def test_017_window_close_value_0(self):
        actual = evaluate_task(task(action="CLOSE", value=0), context(vehicle_state={"speed_kmh": 65}))
        self.assertDecision(actual, "EXECUTE")

    def test_018_window_close_non_zero_rejected(self):
        actual = evaluate_task(task(action="CLOSE", value=1), context())
        self.assertDecision(actual, "REJECT", "PARAM-WINDOW-CLOSE")

    def test_019_ambiguous_requires_confirmation(self):
        actual = evaluate_task(task(ambiguous=True), context())
        self.assertDecision(actual, "REQUIRE_CONFIRMATION", "AMBIG-REQUIRE-CONFIRMATION")

    def test_020_conflict_requires_confirmation(self):
        actual = evaluate_task(task(conflict=True), context())
        self.assertDecision(actual, "REQUIRE_CONFIRMATION", "CONFLICT-UNCLEAR")

    def test_021_known_fault_failed(self):
        actual = evaluate_task(task(target="SEAT_HEATER", action="SET_LEVEL", value=2, unit="LEVEL"), context(device_faults=["SEAT_HEATER"]))
        self.assertDecision(actual, "FAILED", "FAULT-KNOWN-SEAT_HEATER")

    def test_022_failed_task_does_not_block_independent_task(self):
        tasks = [
            task(task_id="task-01", target="SEAT_HEATER", action="SET_LEVEL", value=2, unit="LEVEL"),
            task(task_id="task-02", target="CLIMATE", action="SET_TEMPERATURE", value=22, unit="CELSIUS"),
        ]
        results = evaluate_tasks(tasks, context(device_faults=["SEAT_HEATER"]))
        self.assertDecision(results[0], "FAILED")
        self.assertDecision(results[1], "EXECUTE")

    def test_023_user_cancel_confirmation_rejected(self):
        self.assertDecision(apply_confirmation("task-01", False), "REJECT", "CONFIRMATION-USER-CANCEL")

    def test_deterministic_result(self):
        current_task = task(value=10)
        current_context = context(vehicle_state={"speed_kmh": 60})
        self.assertEqual(evaluate_task(current_task, current_context), evaluate_task(current_task, current_context))

    def test_ai_like_field_cannot_override_permission(self):
        actual = evaluate_task(task(ai_suggestion="EXECUTE"), context(user_role="TEMPORARY_GUEST"))
        self.assertDecision(actual, "REJECT", "PERM-WINDOW-GUEST-DENY")


if __name__ == "__main__":
    unittest.main()
