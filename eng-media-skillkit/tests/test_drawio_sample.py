import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


SKILL = Path(__file__).resolve().parents[1] / "skills" / "drawio-skill"
SAMPLE = SKILL / "assets" / "lab-workflow.drawio"
VALIDATOR = SKILL / "scripts" / "validate.py"


class DrawioSampleTests(unittest.TestCase):
    def validate(self, path, *flags):
        return subprocess.run(
            [sys.executable, str(VALIDATOR), str(path), "--strict", "--json", *flags],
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

    def calibration_workflow(self):
        document = ET.parse(SAMPLE)
        page = ET.parse(SAMPLE).find("diagram")
        page.set("id", "calibration")
        page.set("name", "Calibration check")
        for step, label in (("setup", "Read calibration CSV"),
                            ("record", "Subtract sensor zero"),
                            ("plot", "Check residuals")):
            page.find(f".//mxCell[@id='{step}']").set("value", label)
        document.getroot().append(page)
        return document, page

    def check_document(self, document, expected, *flags):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "calibration.drawio"
            document.write(path, encoding="utf-8")
            result = self.validate(path, *flags)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_second_page_broken_connection_and_valid_fixed_endpoint(self):
        document, page = self.calibration_workflow()
        self.assertEqual(self.check_document(document, 0)["findings"], [])
        edge = page.find(".//mxCell[@id='record-to-plot']")
        del edge.attrib["target"]
        finding, = self.check_document(document, 1)["findings"]
        self.assertEqual(finding["code"], "E-DANGLING-END")
        self.assertEqual((finding["page_number"], finding["page_name"]), (2, "Calibration check"))
        point = ET.SubElement(edge.find("mxGeometry"), "mxPoint",
                              {"as": "targetPoint", "x": "470", "y": "130"})
        self.assertEqual(self.check_document(document, 0)["findings"], [])
        point.set("x", "NaN")
        self.assertEqual(self.check_document(document, 1)["errors"], 1)

    def test_incomplete_second_page_is_rejected(self):
        document, page = self.calibration_workflow()
        page.find("mxGraphModel").remove(page.find("mxGraphModel/root"))
        finding, = self.check_document(document, 1)["findings"]
        self.assertEqual(finding["code"], "E-GRAPH-ROOT")
        self.assertEqual(finding["page_number"], 2)

    def test_json_score_for_overlapping_calibration_boxes(self):
        document, page = self.calibration_workflow()
        page.find(".//mxCell[@id='plot']/mxGeometry").set("x", "390")
        report = self.check_document(document, 1, "--score")
        self.assertEqual(report["score"], 5)
        self.assertEqual(report["findings"][0]["code"], "W-OVERLAP")
