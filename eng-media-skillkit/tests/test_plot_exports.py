import ast
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import Mock, call


GUIDE = (Path(__file__).resolve().parents[1] / "skills" / "academic-plotting"
         / "references" / "data-visualization.md")


class PlotExportTests(unittest.TestCase):
    def test_export_example_accepts_paths_and_creates_both_formats(self):
        # Run only the documented helper with a recording figure. The offline
        # installer test suite does not depend on a Matplotlib installation.
        setup = re.search(r"```python\n(.*?)```", GUIDE.read_text(encoding="utf-8"), re.S)
        tree = ast.parse(setup.group(1))
        helper = next(node for node in tree.body
                      if isinstance(node, ast.FunctionDef) and node.name == "save_figure")
        pyplot = Mock()
        namespace = {"Path": Path, "plt": pyplot}
        exec(compile(ast.Module(body=[helper], type_ignores=[]), str(GUIDE), "exec"), namespace)
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "calibration.pdf files" / "load.cell.pdf"
            figure = Mock()
            namespace["save_figure"](figure, target)
            self.assertTrue(target.parent.is_dir())
            self.assertEqual(figure.savefig.call_args_list, [
                call(target), call(target.with_suffix(".png"), dpi=300),
            ])
            pyplot.close.assert_called_once_with(figure)
