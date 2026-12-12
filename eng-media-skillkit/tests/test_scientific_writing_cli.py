import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "scientific-writing"


class CalibrationReportTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name)

    def check(self, tool, *files, errors=()):
        result = subprocess.run([sys.executable, str(SKILL / "scripts" / tool), *files],
                                cwd=self.work, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, int(bool(errors)), result.stdout + result.stderr)
        issues = json.loads(result.stdout)["issues"]
        self.assertCountEqual([i["code"] for i in issues if i["severity"] == "error"], errors)

    def write_sources(self, *titles, url=""):
        template = SKILL / "assets" / "source_manifest_template.json"
        source = json.loads(template.read_text(encoding="utf-8"))["sources"][0]
        source.update(source_type="report", locator="表 1")
        source["identifiers"]["url"] = url
        sources = [dict(source, title=title, evidence_id=f"E{i:03d}")
                   for i, title in enumerate(titles, 1)]
        (self.work / "sources.json").write_text(
            json.dumps({"schema_version": "1.0", "sources": sources}, ensure_ascii=False),
            encoding="utf-8-sig",
        )

    def test_chinese_titles_and_duplicate_url(self):
        self.write_sources("称重传感器标定 2026", "温度传感器标定 2026")
        self.check("check_references.py", "sources.json")
        self.write_sources("传感器标定", "传感器标定")
        self.check("check_references.py", "sources.json", errors=["POSSIBLE_DUPLICATE_TITLE"])
        self.write_sources("加载阶段", "卸载阶段", url="https://example.org/calibration")
        self.check("check_references.py", "sources.json", errors=["DUPLICATE_URL"])

    def test_percentage_signs_and_denominator(self):
        fact = dict(concept="采样合格率", analysis_set="全体", numerator=10, denominator=11,
                    sample_size=11, value=90.9, evidence_ids=["E001"])
        facts = [dict(fact, fact_id="N001", section="Results", unit="percent"),
                 dict(fact, fact_id="N002", section="摘要", unit="％")]
        path = self.work / "numbers.json"
        registry = dict(schema_version="1.0", numeric_facts=facts, methods=[], results=[])
        path.write_text(json.dumps(registry), encoding="utf-8-sig")
        self.check("check_consistency.py", "numbers.json")
        for unit in ("%", "％"):
            registry["numeric_facts"] = [dict(facts[0], unit=unit, value=70)]
            path.write_text(json.dumps(registry), encoding="utf-8")
            self.check("check_consistency.py", "numbers.json",
                       errors=["PERCENT_DENOMINATOR_MISMATCH"])

    def test_bom_in_report_and_csv_preserves_claim_hash_and_verification_checks(self):
        self.write_sources("模拟载荷标定")
        text = "模拟传感器输出斜率为 0.500 mV/N。"
        digest = hashlib.sha256(text.encode()).hexdigest()
        (self.work / "report.md").write_text(text + " [claim:C001] [evidence:E001]",
                                             encoding="utf-8-sig")
        (self.work / "claims.csv").write_text(
            "claim_id,section,claim_kind,claim_text_sha256,evidence_ids,verification_status,"
            "uncertainty,analysis_intent\n"
            f"C001,结果,numeric,{digest},E001,unverified,not_estimated,descriptive\n",
            encoding="utf-8-sig",
        )
        self.check("audit_claims.py", "report.md", "claims.csv", "sources.json",
                   errors=["CLAIM_NOT_VERIFIED", "UNVERIFIED_CLAIM_EVIDENCE",
                           "UNVERIFIED_CITATION_MARKER"])


class ScientificWritingTests(unittest.TestCase):
    def test_running_installed_tools_keeps_skill_updatable(self):
        env = os.environ.copy()
        env.pop("PYTHONDONTWRITEBYTECODE", None)
        env.pop("PYTHONPYCACHEPREFIX", None)
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "skills"
            installer = [sys.executable, str(ROOT / "install.py"), "--dest", str(dest),
                         "--skill", "scientific-writing"]
            subprocess.run([*installer, "install"], check=True, capture_output=True)
            scripts = dest / "scientific-writing" / "scripts"
            for script in sorted(scripts.glob("*.py")):
                if not script.name.startswith("_"):
                    with self.subTest(script=script.name):
                        subprocess.run([sys.executable, str(script), "--help"], env=env,
                                       capture_output=True, check=True)
            status = subprocess.run([*installer, "status"], check=True,
                                    capture_output=True, text=True)
            self.assertIn("scientific-writing: current", status.stdout)
            subprocess.run([*installer, "uninstall"], check=True, capture_output=True)
