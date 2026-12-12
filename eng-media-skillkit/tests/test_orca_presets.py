"""Exercise JSON export with synthetic metadata, without a slicer or printer."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "skills/print3d/scripts/orca_presets.py"


class PresetExportTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.out = self.root / "export"
        self.preset("machine", "Example lab machine")
        self.preset("process", "Example lab process")
        self.preset("filament", "Example parent", marker="inherited")
        self.preset("filament", "Example material", inherits="Example parent")

    def preset(self, kind, name, **fields):
        path = self.root / (name + ".json")
        path.write_text(json.dumps(dict(type=kind, name=name, **fields)), encoding="utf-8-sig")
        return path

    def export(self, *args, success=True):
        run = subprocess.run([
            sys.executable, str(SCRIPT), "--profiles", str(self.root), "--out", str(self.out),
            "--printer", "Example lab machine", "--process", "Example lab process",
            "--filament", "Example material", *args,
        ], capture_output=True, text=True)
        self.assertEqual(run.returncode == 0, success, run.stderr)
        if success:
            return json.loads(run.stdout)
        self.assertNotIn("Traceback", run.stderr)
        return run.stderr

    def test_invalid_second_material_keeps_previous_set_and_allows_retry(self):
        self.out.mkdir()
        original = self.out / "printer.json"
        original.write_bytes(b'{"previous": true}')
        self.export("--filament", "Unknown sample material", success=False)
        self.assertEqual(list(self.out.iterdir()), [original])
        self.assertEqual(original.read_bytes(), b'{"previous": true}')
        self.preset("filament", "Second sample")
        for _ in range(2):
            result = self.export("--filament", "Second sample")
            self.assertEqual(len(result["filaments"]), 2)
            first = json.loads(Path(result["filaments"][0]).read_text(encoding="utf-8"))
            self.assertEqual(first["marker"], "inherited")

    def test_type_mismatch_and_cycle_are_rejected_before_export(self):
        wrong = self.root / "Example material.json"
        self.assertIn("Expected a process", self.export("--process", str(wrong), success=False))
        self.preset("filament", "Example parent", inherits="Example material")
        self.assertIn("Circular inheritance", self.export(success=False))
        self.assertFalse(self.out.exists())

    def test_write_failure_restores_previous_files(self):
        spec = importlib.util.spec_from_file_location("orca_presets", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.out.mkdir()
        first, second = self.out / "printer.json", self.out / "process.json"
        first.write_bytes(b"old machine")
        second.write_bytes(b"old process")
        replace = Path.replace

        def fail_last_move(path, target):
            if path.name == "process.json.new":
                raise OSError("interrupted export")
            return replace(path, target)

        with mock.patch.object(Path, "replace", fail_last_move):
            with self.assertRaisesRegex(OSError, "interrupted export"):
                module.write_presets(self.out, {first: {}, second: {}})
        self.assertEqual(first.read_bytes(), b"old machine")
        self.assertEqual(second.read_bytes(), b"old process")
        self.assertEqual(set(self.out.iterdir()), {first, second})
