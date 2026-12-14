"""Exercises from the engineering data guides with synthetic inputs only."""

from importlib.util import find_spec
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


def needs(*modules):
    missing = [name for name in modules if find_spec(name) is None]
    return unittest.skipIf(bool(missing), "Optional packages missing: " + ", ".join(missing))


def run(skill, *args, encoding="utf-8"):
    return subprocess.run(
        [sys.executable, "-B", *args], cwd=ROOT / "skills" / skill,
        capture_output=True, encoding="utf-8", timeout=120,
        env={**os.environ, "PYTHONIOENCODING": encoding, "MPLBACKEND": "Agg"},
    )


class DataExamples(unittest.TestCase):
    @needs("numpy", "pandas", "pydoe")
    def test_repeatable_six_run_design(self):
        script = """
from scripts.doe_designs import full_factorial
factors = {"layer_mm": [0.1, 0.2, 0.3], "speed_mm_s": [30, 60]}
first = full_factorial(factors, seed=14)
second = full_factorial(factors, seed=14)
assert first.equals(second)
print(first.to_json(orient='records'))
"""
        result = run("experimental-design", "-c", script)
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = json.loads(result.stdout)
        self.assertEqual([r["run_order"] for r in rows], list(range(1, 7)))
        self.assertCountEqual([(r["layer_mm"], r["speed_mm_s"]) for r in rows],
                              [(h, v) for h in (0.1, 0.2, 0.3) for v in (30, 60)])

    @needs("numpy", "scipy", "statsmodels", "pandas", "matplotlib")
    def test_sample_size_for_two_independent_groups(self):
        result = run("statistical-power", "-c",
                     "from scripts.power import sample_size; "
                     "print(sample_size('t_ind', effect_size=0.5, power=0.8, alpha=0.05))")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(int(result.stdout), 64)

    @needs("pint")
    def test_temperature_uncertainty_has_no_offset(self):
        result = run("uncertainty-and-units", "scripts/convert_units.py",
                     "--value", "25", "--unit", "degC", "--to", "degF", "--uncertainty", "0.2")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertAlmostEqual(data["value"], 77)
        self.assertAlmostEqual(data["uncertainty"], 0.36)
        self.assertEqual(data["uncertainty_unit"], "delta_degF")

    @needs("numpy", "scipy", "statsmodels", "pandas", "matplotlib")
    def test_csv_diagnostics_preserve_group_labels(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "尺寸.csv"
            source.write_text("批次,直径\n甲,10.1\n甲,10.2\n甲,9.9\n甲,10.0\n"
                              "乙,9.8\n乙,10.0\n乙,10.1\n乙,9.7\n", encoding="utf-8-sig")
            result = run("statistical-analysis", "scripts/assumption_checks.py", "--csv", str(source),
                         "--value", "直径", "--group", "批次", encoding="cp1252")
        self.assertEqual(result.returncode, 0, result.stderr)
        for group in ("甲", "乙"):
            self.assertIn(group, result.stdout)

    def test_bilingual_markdown_preview_and_source_protection(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder).resolve() / "报告.md"
            original = "第3组CSV数据\n\n```txt\n第3组CSV数据\n```\n".encode("utf-8-sig")
            source.write_bytes(original)
            dst = source.with_name("报告-formatted.md")
            args = ("baoyu-format-markdown", "scripts/format_markdown.py")
            preview = run(*args, "--check", "--", str(source))
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertFalse(dst.exists())
            result = run(*args, "--", str(source), encoding="cp1252")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(dst.name, result.stdout)
            self.assertEqual(dst.read_bytes(), "第 3 组 CSV 数据\n\n```txt\n第3组CSV数据\n```\n".encode("utf-8-sig"))
            self.assertNotEqual(run(*args, "--", str(source)).returncode, 0)
            self.assertEqual(source.read_bytes(), original)
