"""Behavioral checks for draft and Finish validation."""

import json
import copy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "front-config.valid.json"
SCRIPT = ROOT / "scripts" / "validate_front_config.py"


def example():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def run_validator(config, mode="finish", output=False):
    assert SCRIPT.is_file(), f"Validator script is missing: {SCRIPT}"
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / "front-config.json"
        source.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
        command = [sys.executable, str(SCRIPT), "--input", str(source), "--mode", mode]
        if output:
            target = Path(directory) / "validation.json"
            command.extend(["--output", str(target)])
        result = subprocess.run(command, capture_output=True, text=True)
        payload = json.loads(target.read_text(encoding="utf-8") if output else result.stdout)
        return result, payload


def error_paths(payload):
    return {error["path"] for error in payload["errors"]}


class ValidatorTests(unittest.TestCase):
    def assert_blocked_at(self, config, path, mode="finish"):
        result, payload = run_validator(config, mode)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertFalse(payload["valid"])
        self.assertIn(path, error_paths(payload))
        for error in payload["errors"]:
            self.assertEqual(set(error), {"code", "path", "message", "stage"})

    def test_example_is_valid_in_both_modes(self):
        for mode in ("draft", "finish"):
            with self.subTest(mode=mode):
                result, payload = run_validator(example(), mode)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue(payload["valid"])
                self.assertEqual(payload["errors"], [])
                self.assertIn("warnings", payload)
                self.assertIn("summary", payload)

    def test_output_file_contains_json_diagnostic(self):
        result, payload = run_validator(example(), output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertTrue(payload["valid"])

    def test_missing_front_name_blocks_both_modes(self):
        config = example()
        del config["front"]["name"]
        for mode in ("draft", "finish"):
            self.assert_blocked_at(config, "front.name", mode)

    def test_missing_initiative_owner_blocks_finish(self):
        config = example()
        del config["initiatives"][0]["owner"]
        self.assert_blocked_at(config, "initiatives[0].owner")

    def test_unknown_dependency_source_blocks_both_modes(self):
        config = example()
        config["dependencies"][0]["source_id"] = "INI-UNKNOWN"
        for mode in ("draft", "finish"):
            self.assert_blocked_at(config, "dependencies[0].source_id", mode)

    def test_missing_pmbok_gate_blocks_finish(self):
        config = example()
        config["gates"] = [gate for gate in config["gates"] if gate["id"] != "GATE-A-EST-RIS"]
        self.assert_blocked_at(config, "gates")

    def test_open_item_requires_owner_decision_and_iso_review_date_in_draft(self):
        for field in ("owner", "pending_decision", "review_date"):
            with self.subTest(field=field):
                config = example()
                config["open_items"][0][field] = ""
                self.assert_blocked_at(config, f"open_items[0].{field}", "draft")
        config = example()
        config["open_items"][0]["review_date"] = "2026-13-50"
        self.assert_blocked_at(config, "open_items[0].review_date", "draft")

    def test_draft_allows_phase_fields_missing_but_finish_blocks(self):
        for field in ("tangible_output", "exit_criteria", "next_gate_id", "period"):
            with self.subTest(field=field):
                config = example()
                phase = config["initiatives"][0]["phases"][1]
                if field == "period":
                    phase["period"] = None
                else:
                    phase[field] = None
                draft, draft_payload = run_validator(config, "draft")
                self.assertEqual(draft.returncode, 0, draft_payload)
                finish, finish_payload = run_validator(config, "finish")
                self.assertEqual(finish.returncode, 1, finish_payload)
                expected = "initiatives[0].phases[1].schedule" if field == "period" else f"initiatives[0].phases[1].{field}"
                self.assertIn(expected, error_paths(finish_payload))

    def test_finish_requires_metric_risk_backlog_and_cadence(self):
        mutations = (
            ("metrics", "initiatives[0].metrics", lambda c: c["initiatives"][0].update(metrics=[])),
            ("risks", "initiatives[0].risks", lambda c: c["initiatives"][0].update(risks=[])),
            ("backlog", "operational_backlog", lambda c: c.update(operational_backlog=[])),
            ("cadence", "cadence", lambda c: c.update(cadence=[])),
        )
        for name, path, mutate in mutations:
            with self.subTest(name=name):
                config = example()
                mutate(config)
                self.assert_blocked_at(config, path)

    def test_finish_requires_all_seven_confirmed_steps(self):
        config = example()
        config["wizard"]["confirmed_steps"].remove(7)
        self.assert_blocked_at(config, "wizard.confirmed_steps")
        draft, payload = run_validator(config, "draft")
        self.assertEqual(draft.returncode, 0, payload)

    def test_rejects_duplicate_ids_and_self_dependency(self):
        config = example()
        config["initiatives"][1]["id"] = "INI-A"
        self.assert_blocked_at(config, "initiatives[1].id", "draft")
        config = example()
        config["dependencies"][0]["target_id"] = "INI-A"
        self.assert_blocked_at(config, "dependencies[0].target_id", "draft")

    def test_rejects_missing_phase_and_domain(self):
        config = example()
        config["initiatives"][0]["phases"].pop()
        self.assert_blocked_at(config, "initiatives[0].phases", "finish")
        config = example()
        del config["initiatives"][0]["phases"][0]["domains"]["Riscos"]
        self.assert_blocked_at(config, "initiatives[0].phases[0].domains.Riscos", "finish")

    def test_finish_rejects_untraceable_facts_and_estimates(self):
        config = example()
        config["evidence_log"][0]["classification"] = "fato"
        self.assert_blocked_at(config, "evidence_log[0].url_or_path")
        config = example()
        config["initiatives"][0]["metrics"][0]["gap_ids"] = []
        self.assert_blocked_at(config, "initiatives[0].metrics[0].target")

    def test_malformed_references_still_produce_json_diagnostic(self):
        config = example()
        config["dependencies"][0]["evidence_ids"] = [{"bad": "type"}]
        self.assert_blocked_at(config, "dependencies[0].evidence_ids[0]", "draft")
        config = example()
        config["initiatives"][0]["phases"][0]["domains"]["Riscos"] = {"bad": "type"}
        self.assert_blocked_at(config, "initiatives[0].phases[0].domains.Riscos")

    def test_dependency_cycle_blocks_finish(self):
        config = example()
        config["dependencies"].append({"id": "DEP-002", "source_id": "INI-B", "target_id": "INI-A", "condition": "Teste", "delay_impact": "Atraso", "evidence_ids": [], "gap_ids": ["OPEN-002"]})
        self.assert_blocked_at(config, "dependencies")

    def test_advanced_phase_needs_approved_gate(self):
        config = example()
        config["initiatives"][0]["phases"][0]["status"] = "Avançado"
        self.assert_blocked_at(config, "initiatives[0].phases[0].status")

    def test_advanced_phase_needs_accepted_output_and_completed_predecessor(self):
        config = example()
        phase = config["initiatives"][0]["phases"][1]
        phase["status"] = "Avançado"
        gate = next(gate for gate in config["gates"] if gate["id"] == phase["next_gate_id"])
        gate["decision"] = "aprovado"
        gate["decision_record"] = "Output aceito"
        gate["evidence_ids"] = ["EVD-001"]
        self.assert_blocked_at(config, "initiatives[0].phases[1].status")

    def test_invalid_phase_date_and_negative_effort_are_rejected(self):
        config = example()
        config["initiatives"][0]["phases"][0]["start_date"] = "2026-02-30"
        self.assert_blocked_at(config, "initiatives[0].phases[0].start_date")
        config = example()
        config["initiatives"][0]["phases"][0]["effort"]["value"] = -2
        self.assert_blocked_at(config, "initiatives[0].phases[0].effort.value")

    def test_next_gate_must_belong_to_the_same_initiative_and_phase(self):
        for gate_id in ("GATE-A-MVP-GOV", "GATE-B-EST-GOV"):
            with self.subTest(gate_id=gate_id):
                config = example()
                config["initiatives"][0]["phases"][0]["next_gate_id"] = gate_id
                self.assert_blocked_at(config, "initiatives[0].phases[0].next_gate_id")

    def test_phase_predecessor_cannot_reference_itself_or_missing_phase(self):
        for predecessor in ("PH-A-MVP", "PH-MISSING"):
            with self.subTest(predecessor=predecessor):
                config = example()
                config["initiatives"][0]["phases"][1]["predecessor_ids"] = [predecessor]
                self.assert_blocked_at(config, "initiatives[0].phases[1].predecessor_ids[0]", "draft")

    def test_finish_rejects_blank_output_risk_metric_and_gate_text(self):
        mutations = (
            ("initiatives[0].outputs[1]", lambda c: c["initiatives"][0]["outputs"].append("  ")),
            ("initiatives[0].risks[1]", lambda c: c["initiatives"][0]["risks"].append("  ")),
            ("initiatives[0].metrics[0].name", lambda c: c["initiatives"][0]["metrics"][0].update(name="  ")),
            ("initiatives[0].metrics[0].unit", lambda c: c["initiatives"][0]["metrics"][0].update(unit="  ")),
            ("initiatives[0].metrics[0].target", lambda c: c["initiatives"][0]["metrics"][0].update(target="  ")),
            ("gates[0].question", lambda c: c["gates"][0].update(question="  ")),
            ("gates[0].decision", lambda c: c["gates"][0].update(decision="  ")),
            ("gates[0].status", lambda c: c["gates"][0].update(status="  ")),
        )
        for path, mutate in mutations:
            with self.subTest(path=path):
                config = example()
                mutate(config)
                self.assert_blocked_at(config, path)

    def test_invalid_evidence_classification_type_has_json_diagnostic(self):
        for classification in ([], {}):
            with self.subTest(classification=classification):
                config = example()
                config["evidence_log"][0]["classification"] = classification
                result, payload = run_validator(config)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("evidence_log[0].classification", error_paths(payload))
                self.assertFalse(payload["valid"])

    def test_finish_rejects_duplicate_confirmed_step(self):
        config = example()
        config["wizard"]["confirmed_steps"] = [1, 2, 3, 4, 5, 6, 6]
        self.assert_blocked_at(config, "wizard.confirmed_steps")

    def test_phase_predecessor_cycle_blocks_draft_and_finish(self):
        config = example()
        config["initiatives"][0]["phases"][0]["predecessor_ids"] = ["PH-A-MVP"]
        for mode in ("draft", "finish"):
            with self.subTest(mode=mode):
                result, payload = run_validator(config, mode)
                self.assertEqual(result.returncode, 1, result.stderr)
                cycle_errors = [error for error in payload["errors"] if error["code"] == "phase_dependency_cycle"]
                self.assertTrue(cycle_errors, payload)
                self.assertTrue(all(".predecessor_ids[" in error["path"] for error in cycle_errors))

    def test_draft_confirmed_steps_must_be_sequential_prefix(self):
        for steps in ([], [1], [1, 2, 3]):
            with self.subTest(valid=steps):
                config = example()
                config["wizard"]["confirmed_steps"] = steps
                result, payload = run_validator(config, "draft")
                self.assertEqual(result.returncode, 0, payload)
        for steps in ([2], [1, 3], [1, 1], [1, 2, 2], [1, "2"], [True], "1,2"):
            with self.subTest(invalid=steps):
                config = example()
                config["wizard"]["confirmed_steps"] = steps
                self.assert_blocked_at(config, "wizard.confirmed_steps", "draft")

    def test_non_string_gate_domain_has_structured_json_error(self):
        config = example()
        config["gates"][0]["domain"] = {"invalid": "domain"}
        for mode in ("draft", "finish"):
            with self.subTest(mode=mode):
                result, payload = run_validator(config, mode)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("gates[0].domain", error_paths(payload))
                self.assertFalse(payload["valid"])

    def test_current_phase_must_belong_to_its_initiative_in_finish(self):
        for phase_id in (None, "PH-MISSING", "PH-B-EST"):
            with self.subTest(phase_id=phase_id):
                config = example()
                config["initiatives"][0]["current_phase_id"] = phase_id
                self.assert_blocked_at(config, "initiatives[0].current_phase_id")

    def test_gate_status_and_decision_combination_is_checked(self):
        for status, decision in (("Avançado", "pendente"), ("Pronto para gate", "aprovado"),
                                 ("inexistente", "pendente"), ("Bloqueado", "inexistente")):
            with self.subTest(status=status, decision=decision):
                config = example()
                config["gates"][0]["status"] = status
                config["gates"][0]["decision"] = decision
                expected = "gates[0].decision" if decision == "inexistente" else "gates[0].status"
                self.assert_blocked_at(config, expected)
        config = example()
        gate = config["gates"][0]
        gate["status"] = "Avançado"
        gate["decision"] = "aprovado"
        gate["decision_record"] = "Aceito"
        gate["evidence_ids"] = []
        self.assert_blocked_at(config, "gates[0].status")

    def test_backlog_status_must_be_known_and_nonempty(self):
        for mode in ("draft", "finish"):
            for status in (None, "  ", "inexistente"):
                with self.subTest(status=status, mode=mode):
                    config = example()
                    config["operational_backlog"][0]["status"] = status
                    self.assert_blocked_at(config, "operational_backlog[0].status", mode)

    def test_advanced_gate_is_rejected_in_draft_without_approval(self):
        config = example()
        config["gates"][0]["status"] = "Avançado"
        self.assert_blocked_at(config, "gates[0].status", "draft")

    def test_advanced_phase_cannot_be_released_by_blocked_gate(self):
        config = example()
        phase = config["initiatives"][0]["phases"][0]
        phase["status"] = "Avançado"
        gate = next(gate for gate in config["gates"] if gate["id"] == phase["next_gate_id"])
        gate["status"] = "Bloqueado"
        gate["decision"] = "aprovado"
        gate["decision_record"] = "Output aceito pela coordenação"
        self.assertTrue(gate["evidence_ids"])
        for mode in ("draft", "finish"):
            with self.subTest(mode=mode):
                self.assert_blocked_at(config, "initiatives[0].phases[0].status", mode)

    def test_ready_gate_accepts_pending_or_review_and_rejection_requires_blocked(self):
        for mode in ("draft", "finish"):
            for decision in ("pendente", "revisar"):
                with self.subTest(mode=mode, decision=decision):
                    config = example()
                    config["gates"][0].update(status="Pronto para gate", decision=decision, gap_ids=[])
                    result, payload = run_validator(config, mode)
                    self.assertEqual(result.returncode, 0, payload)
            config = example()
            config["gates"][0].update(status="Bloqueado", decision="rejeitado")
            result, payload = run_validator(config, mode)
            self.assertEqual(result.returncode, 0, payload)
            config["gates"][0]["status"] = "Pronto para gate"
            self.assert_blocked_at(config, "gates[0].status", mode)

    def test_ready_gate_requires_evidence_and_resolved_gaps_in_both_modes(self):
        for mode in ("draft", "finish"):
            for change in ({"evidence_ids": []}, {"gap_ids": ["OPEN-002"]}):
                with self.subTest(mode=mode, change=change):
                    config = example()
                    config["gates"][0].update(status="Pronto para gate", gap_ids=[])
                    config["gates"][0].update(change)
                    self.assert_blocked_at(config, "gates[0].status", mode)
            config = example()
            config["gates"][0]["status"] = "Pronto para gate"
            config["open_items"][1]["status"] = "fechado"
            result, payload = run_validator(config, mode)
            self.assertEqual(result.returncode, 0, payload)

    def test_ready_gate_requires_usable_evidence_record_in_both_modes(self):
        for mode in ("draft", "finish"):
            for field in ("source", "evidence"):
                with self.subTest(mode=mode, field=field):
                    config = example()
                    config["gates"][0].update(status="Pronto para gate", gap_ids=[])
                    config["evidence_log"][0][field] = "  "
                    self.assert_blocked_at(config, "gates[0].status", mode)

    def test_ready_gate_requires_pending_or_review_decision_even_in_draft(self):
        config = example()
        config["gates"][0].update(status="Pronto para gate", gap_ids=[], decision=None)
        for mode in ("draft", "finish"):
            self.assert_blocked_at(config, "gates[0].status", mode)

    def test_ready_gate_requires_completed_phase_predecessors_in_both_modes(self):
        for mode in ("draft", "finish"):
            with self.subTest(mode=mode):
                config = example()
                gate = config["gates"][7]
                gate.update(status="Pronto para gate", evidence_ids=["EVD-001"], gap_ids=[])
                self.assert_blocked_at(config, "gates[7].status", mode)
                previous_phase = config["initiatives"][0]["phases"][0]
                previous_phase["status"] = "Avançado"
                self.assert_blocked_at(config, "gates[7].status", mode)
                config["gates"][0].update(status="Avançado", decision="aprovado", decision_record="Output aceito")
                result, payload = run_validator(config, mode)
                self.assertEqual(result.returncode, 0, payload)

    def test_ready_phase_requires_ready_primary_gate_in_both_modes(self):
        for mode in ("draft", "finish"):
            with self.subTest(mode=mode):
                config = example()
                config["initiatives"][0]["phases"][0]["status"] = "Pronto para gate"
                self.assert_blocked_at(config, "initiatives[0].phases[0].status", mode)
                config["gates"][0].update(status="Pronto para gate", gap_ids=[])
                result, payload = run_validator(config, mode)
                self.assertEqual(result.returncode, 0, payload)

    def test_backlog_rejects_self_predecessor_in_both_modes(self):
        config = example()
        config["operational_backlog"][0]["predecessor_ids"] = ["TASK-001"]
        for mode in ("draft", "finish"):
            self.assert_blocked_at(config, "operational_backlog[0].predecessor_ids[0]", mode)

    def test_backlog_rejects_task_cycle_with_structured_path_in_both_modes(self):
        config = example()
        second = config["operational_backlog"][1]
        second.update(initiative_id="INI-A", phase_id="PH-A-EST")
        config["operational_backlog"][0]["predecessor_ids"] = [second["id"]]
        for mode in ("draft", "finish"):
            with self.subTest(mode=mode):
                result, payload = run_validator(config, mode)
                self.assertEqual(result.returncode, 1, payload)
                cycle_errors = [error for error in payload["errors"] if error["code"] == "task_dependency_cycle"]
                self.assertTrue(cycle_errors, payload)
                self.assertTrue(all(error["path"].startswith("operational_backlog[") for error in cycle_errors))

    def test_backlog_phase_must_belong_to_its_initiative_in_both_modes(self):
        config = example()
        config["operational_backlog"][0]["phase_id"] = "PH-B-EST"
        for mode in ("draft", "finish"):
            self.assert_blocked_at(config, "operational_backlog[0].phase_id", mode)

    def test_backlog_predecessor_must_be_same_phase_task_or_preceding_phase(self):
        for mode in ("draft", "finish"):
            for predecessor in ("TASK-002", "PH-A-EST", "PH-A-MVP", "PH-B-EST"):
                with self.subTest(mode=mode, predecessor=predecessor):
                    config = example()
                    config["operational_backlog"][0]["predecessor_ids"] = [predecessor]
                    self.assert_blocked_at(config, "operational_backlog[0].predecessor_ids[0]", mode)

    def test_backlog_accepts_transitive_and_cross_initiative_phase_predecessors(self):
        config = example()
        later = copy.deepcopy(config["operational_backlog"][1])
        later.update(id="TASK-003", phase_id="PH-B-MVP", predecessor_ids=["TASK-001", "PH-A-EST", "PH-B-EST"])
        config["operational_backlog"].append(later)
        for mode in ("draft", "finish"):
            result, payload = run_validator(config, mode)
            self.assertEqual(result.returncode, 0, payload)

    def test_backlog_rejects_end_before_start_in_both_modes(self):
        config = example()
        config["operational_backlog"][0]["end_date"] = "2026-11-01"
        for mode in ("draft", "finish"):
            self.assert_blocked_at(config, "operational_backlog[0].end_date", mode)

    def test_phase_rejects_end_before_start_in_both_modes(self):
        for mode in ("draft", "finish"):
            for start, end in (("2026-11-02", "2025-01-01"),
                               ("2026-11-02", "2026-11-01"),
                               ("2026-11-13", "2026-11-02")):
                with self.subTest(mode=mode, start=start, end=end):
                    config = example()
                    config["initiatives"][0]["phases"][0].update(start_date=start, end_date=end)
                    self.assert_blocked_at(config, "initiatives[0].phases[0].end_date", mode)

    def test_phase_rejects_reversed_dates_in_partial_draft_without_domain_map(self):
        config = example()
        phase = config["initiatives"][0]["phases"][0]
        phase.update(end_date="2025-01-01")
        del phase["domains"]
        self.assert_blocked_at(config, "initiatives[0].phases[0].end_date", "draft")

    def test_phase_accepts_same_day_or_later_end_in_both_modes(self):
        for mode in ("draft", "finish"):
            for end in ("2026-11-02", "2026-11-13"):
                with self.subTest(mode=mode, end=end):
                    config = example()
                    config["initiatives"][0]["phases"][0]["end_date"] = end
                    result, payload = run_validator(config, mode)
                    self.assertEqual(result.returncode, 0, payload)

    def test_finish_requires_initiative_priority_and_status_and_phase_status(self):
        for field in ("priority", "status", "phase_status"):
            with self.subTest(field=field):
                config = example()
                record = config["initiatives"][0]
                path = "initiatives[0]"
                key = field
                if field == "phase_status":
                    record = record["phases"][0]
                    path += ".phases[0]"
                    key = "status"
                del record[key]
                result, payload = run_validator(config, "draft")
                self.assertEqual(result.returncode, 0, payload)
                self.assert_blocked_at(config, f"{path}.{key}")

    def test_priority_is_positive_integer_and_phase_status_is_known(self):
        for mode in ("draft", "finish"):
            for priority in (0, -1, True, 1.5, "1", [], {}):
                with self.subTest(mode=mode, priority=priority):
                    config = example()
                    config["initiatives"][0]["priority"] = priority
                    self.assert_blocked_at(config, "initiatives[0].priority", mode)
            for status in ("inexistente", "  ", [], {}):
                with self.subTest(mode=mode, status=status):
                    config = example()
                    config["initiatives"][0]["phases"][0]["status"] = status
                    self.assert_blocked_at(config, "initiatives[0].phases[0].status", mode)

    def test_present_initiative_status_must_be_nonempty_text(self):
        for mode in ("draft", "finish"):
            for status in ("  ", [], {}):
                with self.subTest(mode=mode, status=status):
                    config = example()
                    config["initiatives"][0]["status"] = status
                    self.assert_blocked_at(config, "initiatives[0].status", mode)

    def test_finish_requires_missing_capacity_to_have_linked_gap(self):
        for capacity in (None, "  "):
            for gap in (None, "OPEN-MISSING", "OPEN-003", [], {}):
                with self.subTest(capacity=capacity, gap=gap):
                    config = example()
                    config["ecosystem"][0].update(capacity=capacity, gap=gap)
                    self.assert_blocked_at(config, "ecosystem[0].gap")
        config = example()
        del config["ecosystem"][0]["capacity"]
        self.assert_blocked_at(config, "ecosystem[0].gap")

    def test_ecosystem_dependency_ids_must_reference_dependencies_in_both_modes(self):
        for mode in ("draft", "finish"):
            for dependency in ("DEP-MISSING", "INI-A", [], {}):
                with self.subTest(mode=mode, dependency=dependency):
                    config = example()
                    config["ecosystem"][0]["dependency_ids"] = [dependency]
                    self.assert_blocked_at(config, "ecosystem[0].dependency_ids[0]", mode)


if __name__ == "__main__":
    unittest.main()
