import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "drawio-skill"
SAMPLE = SKILL / "assets" / "lab-workflow.drawio"
VALIDATOR = SKILL / "scripts" / "validate.py"


class DrawioSampleTests(unittest.TestCase):
    def validate(self, path):
        return subprocess.run(
            [sys.executable, str(VALIDATOR), str(path), "--strict", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_editable_sample_passes_strict_validation(self):
        result = self.validate(SAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["findings"], [])

    def test_validator_detects_a_disconnected_target(self):
        invalid = SAMPLE.read_text(encoding="utf-8").replace('target="plot"', 'target="missing"')
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "broken.drawio"
            path.write_text(invalid, encoding="utf-8")
            result = self.validate(path)
        self.assertEqual(result.returncode, 1, result.stderr)
        findings = json.loads(result.stdout)["findings"]
        self.assertIn("E-DANGLING-END", {item["code"] for item in findings})
