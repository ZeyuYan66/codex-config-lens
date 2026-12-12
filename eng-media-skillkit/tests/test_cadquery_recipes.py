"""Check dimensions of the examples a reader can copy from the CAD guide."""

import importlib.util
import math
from pathlib import Path
import re
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "cadquery-llm"


def example(guide, heading):
    section = (SKILL / guide).read_text(encoding="utf-8").split(heading, 1)[1]
    snippet = re.search(r"```python\n(.*?)```", section, re.S).group(1)
    import cadquery as cq
    namespace = {"cq": cq}
    exec(compile(snippet, str(SKILL / guide), "exec"), namespace)
    result = namespace["result"]
    return result.val() if isinstance(result, cq.Workplane) else result


@unittest.skipUnless(importlib.util.find_spec("cadquery"), "requires CadQuery")
class CadQueryExamples(unittest.TestCase):
    def test_three_methods_give_the_same_three_mm_hole(self):
        import cadquery as cq
        volume = 1000 - math.pi * 1.5**2 * 10
        for heading in ("### Fluent", "### Free Function API", "**Through-hole constructed"):
            with self.subTest(heading=heading), tempfile.TemporaryDirectory() as temp:
                part = example("SKILL.md", heading)
                self.assertTrue(part.isValid())
                path = str(Path(temp) / "drilled.step")
                cq.exporters.export(part, path)
                recovered = cq.importers.importStep(path).val()
                self.assertTrue(recovered.isValid())
                self.assertEqual(len(recovered.Solids()), 1)
                self.assertAlmostEqual(recovered.Volume(), volume, places=5)
                self.assertAlmostEqual(recovered.faces("%CYLINDER").BoundingBox().xlen, 3)

    def test_shell_opens_both_ends(self):
        sleeve = example("patterns/common-patterns.md", "### Shell a solid")
        self.assertTrue(sleeve.isValid())
        self.assertAlmostEqual(sleeve.Volume(), (30 * 20 - 26 * 16) * 15)

    def test_step_sleeve_roundtrip_preserves_one_solid(self):
        import cadquery as cq
        sleeve = example("patterns/common-patterns.md", "### Rectangular sleeve")
        with tempfile.TemporaryDirectory() as temp:
            path = str(Path(temp) / "sleeve.step")
            cq.exporters.export(sleeve, path)
            recovered = cq.importers.importStep(path).val()
        self.assertTrue(recovered.isValid())
        self.assertEqual(len(recovered.Solids()), 1)
        self.assertAlmostEqual(recovered.Volume(), 2760)
