"""Behavioral tests for saving a non-final front briefing."""

from contextlib import redirect_stdout
from io import StringIO
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import save_draft


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "save_draft.py"
EXAMPLE = ROOT / "examples" / "front-config.valid.json"


class SaveDraftTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.config = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        self.config["wizard"]["confirmed_steps"] = [1, 2]
        self.config["front"]["approved_destination"] = None
        self.source = self.directory / "front-config.json"
        self.output_dir = self.directory / "briefings"

    def run_script(self, *extra):
        self.source.write_text(json.dumps(self.config, ensure_ascii=False), encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--input", str(self.source),
             "--output-dir", str(self.output_dir), *extra],
            capture_output=True, text=True,
        )

    def test_saves_original_json_with_only_draft_metadata_and_finish_blockers(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        response = json.loads(result.stdout)
        target = self.output_dir / "briefing-frente-exemplo.json"
        self.assertEqual(response["path"], str(target))
        self.assertEqual(response["completed_stages"], [1, 2])
        self.assertIn("wizard.confirmed_steps", {e["path"] for e in response["finish_errors"]})
        saved = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(set(saved) - set(self.config), {"saved_at", "completed_stages", "validation"})
        self.assertEqual({key: saved[key] for key in self.config}, self.config)
        self.assertEqual(saved["completed_stages"], [1, 2])
        self.assertTrue(saved["validation"]["draft"]["valid"])
        self.assertFalse(saved["validation"]["finish"]["valid"])
        self.assertNotIn("final", saved)
        self.assertEqual(list(self.output_dir.glob("*.docx")), [])
        self.assertEqual(list(self.output_dir.glob("*.xlsx")), [])

    def test_refuses_to_overwrite_without_explicit_flag(self):
        self.assertEqual(self.run_script().returncode, 0)
        target = self.output_dir / "briefing-frente-exemplo.json"
        original = target.read_bytes()
        second = self.run_script()
        self.assertNotEqual(second.returncode, 0)
        self.assertEqual(target.read_bytes(), original)
        third = self.run_script("--overwrite")
        self.assertEqual(third.returncode, 0, third.stdout + third.stderr)

    def test_invalid_draft_does_not_create_destination(self):
        self.config["open_items"][0]["owner"] = ""
        result = self.run_script()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.output_dir.exists())
        self.assertIn("open_items[0].owner", {e["path"] for e in json.loads(result.stdout)["errors"]})

    def test_invalid_draft_preserves_existing_file_even_with_overwrite(self):
        self.output_dir.mkdir()
        target = self.output_dir / "briefing-frente-exemplo.json"
        target.write_bytes(b"original")
        self.config["open_items"][0]["owner"] = ""
        result = self.run_script("--overwrite")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(target.read_bytes(), b"original")

    def test_overwrite_replaces_symlink_without_changing_its_target(self):
        self.output_dir.mkdir()
        outside = self.directory / "outside.json"
        outside.write_bytes(b"outside")
        target = self.output_dir / "briefing-frente-exemplo.json"
        target.symlink_to(outside)
        result = self.run_script("--overwrite")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(target.is_symlink())
        self.assertEqual(outside.read_bytes(), b"outside")
        self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["front"]["name"], "Frente Exemplo")

    def test_failed_fsync_preserves_existing_draft(self):
        self.output_dir.mkdir()
        target = self.output_dir / "briefing-frente-exemplo.json"
        target.write_bytes(b"original")
        self.source.write_text(json.dumps(self.config, ensure_ascii=False), encoding="utf-8")
        with redirect_stdout(StringIO()), patch.object(os, "fsync", side_effect=OSError("fsync failed")):
            result = save_draft.main(["--input", str(self.source), "--output-dir", str(self.output_dir), "--overwrite"])
        self.assertEqual(result, 1)
        self.assertEqual(target.read_bytes(), b"original")
        self.assertEqual(list(self.output_dir.glob(".briefing-*.tmp")), [])

    def test_exclusive_publication_preserves_file_created_during_save(self):
        self.output_dir.mkdir()
        target = self.output_dir / "briefing-frente-exemplo.json"
        self.source.write_text(json.dumps(self.config, ensure_ascii=False), encoding="utf-8")

        def competing_writer(*_args, **_kwargs):
            target.write_bytes(b"competitor")
            raise FileExistsError("already created")

        with redirect_stdout(StringIO()), patch.object(os, "link", side_effect=competing_writer):
            result = save_draft.main(["--input", str(self.source), "--output-dir", str(self.output_dir)])
        self.assertEqual(result, 1)
        self.assertEqual(target.read_bytes(), b"competitor")
        self.assertEqual(list(self.output_dir.glob(".briefing-*.tmp")), [])

    def test_overwrite_rejects_symlink_directory(self):
        outside = self.directory / "outside"
        outside.mkdir()
        self.output_dir.symlink_to(outside, target_is_directory=True)
        result = self.run_script("--overwrite")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list(outside.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
