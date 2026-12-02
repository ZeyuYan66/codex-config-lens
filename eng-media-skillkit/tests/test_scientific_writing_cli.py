import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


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
