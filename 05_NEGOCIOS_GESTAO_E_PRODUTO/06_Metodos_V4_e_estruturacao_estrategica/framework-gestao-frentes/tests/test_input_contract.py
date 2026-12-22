"""Contract checks for the neutral front configuration example."""

import json
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = SKILL_ROOT / "examples" / "front-config.valid.json"
DOMAINS = {
    "Governança",
    "Escopo",
    "Cronograma",
    "Finanças",
    "Stakeholders",
    "Recursos",
    "Riscos",
}
PHASES = ["Estudo/Planejamento", "MVP", "Fase 1", "Fase 2", "Fase N"]


class FrontConfigContractTests(unittest.TestCase):
    def load_config(self):
        self.assertTrue(EXAMPLE.is_file(), f"Missing contract example: {EXAMPLE}")
        return json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_root_and_version(self):
        config = self.load_config()
        required_root = {
            "schema_version", "front", "domains", "initiatives", "ecosystem",
            "dependencies", "gates", "cadence", "evidence_log", "assumptions",
            "open_items", "operational_backlog",
        }
        self.assertTrue(required_root <= config.keys())
        self.assertEqual(config["schema_version"], "1.0.0")

    def test_initiatives_and_domains(self):
        config = self.load_config()
        self.assertTrue([item["name"] for item in config["initiatives"]])
        self.assertEqual(set(config["domains"]), DOMAINS)
        self.assertEqual(len(config["initiatives"]), 2)

    def test_each_initiative_has_five_ordered_phases(self):
        config = self.load_config()
        for initiative in config["initiatives"]:
            with self.subTest(initiative=initiative["id"]):
                self.assertEqual([phase["name"] for phase in initiative["phases"]], PHASES)
                for phase in initiative["phases"]:
                    self.assertEqual(set(phase["domains"]), DOMAINS)

    def test_open_items_are_actionable(self):
        config = self.load_config()
        self.assertTrue(config["open_items"])
        for item in config["open_items"]:
            with self.subTest(item=item["id"]):
                self.assertTrue(item["owner"])
                self.assertTrue(item["review_date"])
                self.assertTrue(item["pending_decision"])

    def test_unknown_ecosystem_values_link_to_actionable_gap(self):
        config = self.load_config()
        open_items = {item["id"]: item for item in config["open_items"]}
        for entity in config["ecosystem"]:
            for field in ("capacity", "availability", "cost", "sla"):
                if field in entity and entity[field] is None:
                    with self.subTest(entity=entity["id"], field=field):
                        gap_id = entity.get("gap")
                        self.assertIn(gap_id, open_items)
                        gap = open_items[gap_id]
                        self.assertIn(entity["id"], gap["related_ids"])
                        self.assertTrue(gap["owner"])
                        self.assertTrue(gap["review_date"])

    def test_cross_initiative_dependency_uses_existing_ids(self):
        config = self.load_config()
        ids = {item["id"] for item in config["initiatives"]}
        self.assertTrue(config["dependencies"])
        for dependency in config["dependencies"]:
            self.assertIn(dependency["source_id"], ids)
            self.assertIn(dependency["target_id"], ids)
            self.assertNotEqual(dependency["source_id"], dependency["target_id"])

    def test_seven_gates_per_phase_resolve_from_domain_map(self):
        config = self.load_config()
        gates_by_id = {gate["id"]: gate for gate in config["gates"]}
        self.assertEqual(len(gates_by_id), 2 * 5 * 7)
        for initiative in config["initiatives"]:
            for phase in initiative["phases"]:
                for domain, gate_id in phase["domains"].items():
                    with self.subTest(phase=phase["id"], domain=domain):
                        gate = gates_by_id[gate_id]
                        self.assertEqual(gate["initiative_id"], initiative["id"])
                        self.assertEqual(gate["phase_id"], phase["id"])
                        self.assertEqual(gate["domain"], domain)
                        self.assertTrue(gate["owner"])
                        self.assertTrue(gate["review_date"])


if __name__ == "__main__":
    unittest.main()
