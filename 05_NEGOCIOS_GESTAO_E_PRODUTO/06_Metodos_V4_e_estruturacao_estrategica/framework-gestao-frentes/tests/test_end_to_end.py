"""Exercise the real finish CLIs against one isolated source configuration."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile


ROOT = Path(__file__).resolve().parents[1]
RUNTIME = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies"
PYTHON = RUNTIME / "python/python.exe"
NODE = RUNTIME / "node/bin/node.exe"
SHEETS = ["Resumo", "Descoberta", "Ecossistema", "Gantt Operacional",
          "Portfólio", "Dependências", "Gates PMBOK", "Gantt Estratégico", "Cadência"]
HANDOFF = ("Planejamento concluído. A execução e o acompanhamento passam ao chairman "
           "ou gestor designado; esta skill não inicia essas etapas.")


class EndToEndTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="front-e2e-")
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.source = self.directory / "front-config.json"
        self.config = json.loads((ROOT / "examples/front-config.valid.json").read_text(encoding="utf-8"))
        self.workbook = self.directory / "out/planejamento.xlsx"
        self.document = self.directory / "out/documento.docx"
        self.config["front"]["approved_destination"].update(
            workbook="out/planejamento.xlsx", document="out/documento.docx")

    def save(self):
        self.source.write_text(json.dumps(self.config, ensure_ascii=False), encoding="utf-8")

    def run_cli(self, executable, script, *arguments):
        env = os.environ.copy()
        env["FRONT_WORKBOOK_PYTHON"] = str(PYTHON)
        return subprocess.run(
            [str(executable), str(ROOT / "scripts" / script), "--input", str(self.source),
             *map(str, arguments)], cwd=self.directory, env=env,
            capture_output=True, text=True, timeout=180)

    def build_both(self):
        return [
            self.run_cli(NODE, "build_front_workbook.mjs", "--output", self.workbook),
            self.run_cli(PYTHON, "build_planning_document.py", "--output", self.document),
        ]

    def test_finish_builds_exactly_two_readable_artifacts_from_the_same_json(self):
        self.config["initiatives"][0]["metrics"].extend([
            {"name": "Métrica E2E exclusiva 73", "target": 37.625, "unit": "unidades E2E 73",
             "evidence_ids": ["EVD-001"], "gap_ids": ["OPEN-003"]},
            {"name": "Métrica E2E zero 82", "target": 0, "unit": "unidades E2E 82",
             "evidence_ids": ["EVD-001"], "gap_ids": []},
            {"name": "Métrica E2E textual 91", "target": "Meta exclusiva E2E 91", "unit": "unidades E2E 91",
             "evidence_ids": [], "gap_ids": ["OPEN-003"]},
        ])
        self.save()
        validated = self.run_cli(PYTHON, "validate_front_config.py", "--mode", "finish")
        self.assertEqual(validated.returncode, 0, validated.stdout + validated.stderr)
        for result in self.build_both():
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(sorted(p.name for p in self.workbook.parent.iterdir()),
                         ["documento.docx", "planejamento.xlsx"])
        for artifact in (self.workbook, self.document):
            self.assertGreater(artifact.stat().st_size, 0)
            with zipfile.ZipFile(artifact) as package:
                self.assertIsNone(package.testzip())
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        with zipfile.ZipFile(self.workbook) as package:
            workbook = ET.fromstring(package.read("xl/workbook.xml"))
            self.assertEqual([s.get("name") for s in workbook.findall("s:sheets/s:sheet", ns)], SHEETS)
            shared_strings = ["".join(node.itertext()) for node in
                              ET.fromstring(package.read("xl/sharedStrings.xml")).findall("s:si", ns)]
            metric_cells = {}
            for sheet_number, column, first_row in [(1, "I", 6), (5, "F", 2)]:
                sheet = ET.fromstring(package.read(f"xl/worksheets/sheet{sheet_number}.xml"))
                for index, initiative in enumerate(self.config["initiatives"]):
                    cell = sheet.find(f".//s:c[@r='{column}{first_row + index}']", ns)
                    self.assertIsNotNone(cell)
                    self.assertIsNone(cell.find("s:f", ns), "Métricas não devem virar fórmulas")
                    metric_cells[sheet_number, initiative["id"]] = (
                        shared_strings[int(cell.find("s:v", ns).text)] if cell.get("t") == "s"
                        else cell.findtext("s:v", default="", namespaces=ns) if cell.get("t") == "str"
                        else "".join(node.text or "" for node in cell.findall(".//s:t", ns)))
            workbook_text = " ".join(
                node.text or "" for name in package.namelist()
                if name.startswith("xl/") and name.endswith(".xml")
                for node in ET.fromstring(package.read(name)).iter()
                if node.tag.rsplit("}", 1)[-1] in ("t", "v"))
        with zipfile.ZipFile(self.document) as package:
            document = ET.fromstring(package.read("word/document.xml"))
            document_text = " ".join(node.text or "" for node in document.iter()
                                     if node.tag.endswith("}t"))
            word_ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
            metric_rows = {}
            for row in document.findall(".//w:tr", word_ns):
                cells = ["".join(node.text or "" for node in cell.findall(".//w:t", word_ns))
                         for cell in row.findall("w:tc", word_ns)]
                if len(cells) == 5:
                    metric_rows[cells[0]] = cells
        self.assertIn("Documento de Planejamento", document_text)
        self.assertIn(HANDOFF, document_text)
        for value in [self.config["front"]["name"], self.config["front"]["purpose"],
                      *[item["name"] for item in self.config["initiatives"]]]:
            self.assertIn(value, workbook_text)
            self.assertIn(value, document_text)
        for initiative in self.config["initiatives"]:
            for metric in initiative["metrics"]:
                metric_row = metric_rows.get(metric["name"])
                self.assertIsNotNone(metric_row, metric["name"])
                self.assertEqual(metric_row, [
                    metric["name"], "A confirmar" if metric["target"] is None else str(metric["target"]),
                    metric["unit"], "; ".join(metric["evidence_ids"]) or "Nenhum registrado",
                    "; ".join(metric["gap_ids"]) or "Nenhum registrado",
                ])
                for sheet_number in (1, 5):
                    matching_lines = [line for line in metric_cells[sheet_number, initiative["id"]].splitlines()
                                      if metric["name"] in line]
                    self.assertEqual(len(matching_lines), 1)
                    for part in [f"Meta: {metric_row[1]}", f"Unidade: {metric['unit']}",
                                 *metric["evidence_ids"], *metric["gap_ids"]]:
                        self.assertIn(part, matching_lines[0])
                for value in [metric["name"], metric["unit"],
                              "A confirmar" if metric["target"] is None else str(metric["target"]),
                              *metric["evidence_ids"], *metric["gap_ids"]]:
                    with self.subTest(metric=metric["name"], value=value):
                        self.assertIn(value, workbook_text)
                        self.assertIn(value, document_text)

    def test_missing_owner_risks_and_gate_blocks_both_final_artifacts(self):
        initiative = self.config["initiatives"][0]
        initiative["owner"] = ""
        initiative["risks"] = []
        initiative["phases"][0]["next_gate_id"] = ""
        self.save()
        result = self.run_cli(PYTHON, "validate_front_config.py", "--mode", "finish")
        self.assertNotEqual(result.returncode, 0)
        paths = {error["path"] for error in json.loads(result.stdout)["errors"]}
        self.assertTrue({"initiatives[0].owner", "initiatives[0].risks",
                         "initiatives[0].phases[0].next_gate_id"}.issubset(paths), paths)
        for built in self.build_both():
            self.assertNotEqual(built.returncode, 0, built.stdout + built.stderr)
        self.assertFalse(self.workbook.exists())
        self.assertFalse(self.document.exists())
        self.assertFalse(self.workbook.parent.exists())

    def test_partial_draft_is_accepted_but_unconfirmed_steps_cannot_finish(self):
        self.config["wizard"]["confirmed_steps"] = [1, 2]
        self.save()
        draft = self.run_cli(PYTHON, "validate_front_config.py", "--mode", "draft")
        self.assertEqual(draft.returncode, 0, draft.stdout + draft.stderr)
        for built in self.build_both():
            self.assertNotEqual(built.returncode, 0, built.stdout + built.stderr)
        self.assertFalse(self.workbook.exists())
        self.assertFalse(self.document.exists())

    def test_final_builders_reject_unapproved_destinations(self):
        self.save()
        self.workbook = self.directory / "unapproved/planejamento.xlsx"
        self.document = self.directory / "unapproved/documento.docx"
        for artifact, built in zip((self.workbook, self.document), self.build_both()):
            with self.subTest(artifact=artifact.suffix):
                self.assertNotEqual(built.returncode, 0, "Builder publicou em destino não aprovado")
                self.assertFalse(artifact.exists())


if __name__ == "__main__":
    unittest.main()
