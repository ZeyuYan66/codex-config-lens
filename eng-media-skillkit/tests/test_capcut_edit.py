import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "capcut-edit" / "scripts"


class CapcutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bash = shutil.which("bash")
        if os.name == "nt" and shutil.which("git"):
            git_bash = Path(shutil.which("git")).parents[1] / "bin" / "bash.exe"
            if git_bash.is_file():
                cls.bash = str(git_bash)
        if not cls.bash or not shutil.which("node"):
            raise unittest.SkipTest("needs Bash and Node.js")
        probe = subprocess.run([cls.bash, "--noprofile", "--norc", "-c", "command -v node"],
                               capture_output=True)
        if probe.returncode:
            raise unittest.SkipTest("Bash cannot start Node.js on this runner")

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.env = dict(os.environ, XDG_CONFIG_HOME=str(self.work / "config"),
                        CAPCUT_EFFECT_CACHE=str(self.work / "effects"), TMPDIR=self.work.as_posix())

    def script(self, name, *args, success=True):
        run = subprocess.run([self.bash, "--noprofile", "--norc", (SCRIPTS / name).as_posix(), *args],
                             cwd=self.work, capture_output=True, encoding="utf-8", env=self.env)
        self.assertEqual(run.returncode == 0, success, run.stderr)
        if success:
            return json.loads(run.stdout)

    def test_invalid_animation_preserves_draft_and_backup(self):
        draft, backup = self.work / "clip.json", self.work / "clip.json.bak"
        segments = [{"id": name, "target_timerange": {"duration": 1500000}}
                    for name in ("abcdef01", "abcdef02")]
        original = json.dumps({"materials": {}, "tracks": [{"type": "video", "segments": segments}]})
        draft.write_text(original, encoding="utf-8")
        backup.write_bytes(b"previous backup")
        for prefix, duration in (("abcdef01", "badms"), ("abcdef01", "1.2oops"), ("abcdef", "0.3s")):
            self.script("anim.sh", draft.name, prefix, "fade-out", duration, success=False)
            self.assertEqual(draft.read_text(encoding="utf-8"), original)
            self.assertEqual(backup.read_bytes(), b"previous backup")
        result = self.script("anim.sh", draft.name, "ABCDEF02", "fade-out", "0:00.3")
        self.assertEqual((result["start_us"], result["duration_us"]), (1200000, 300000))
        self.assertEqual(backup.read_text(encoding="utf-8"), original)

    def test_short_clip_with_quoted_path_and_title(self):
        cli = shutil.which("capcut-cli") or shutil.which("capcut")
        if not cli:
            self.skipTest("needs capcut-cli")
        source = self.work / "drafts"
        source.mkdir()
        for args in (["init", "meter", "--drafts", str(source), "--template", "bundled"],
                     ["add-video", "drafts/meter", str(ROOT / "docs/examples/calibration.mp4"), "0s", "7.5s"]):
            subprocess.run([cli, *args], cwd=self.work, env=self.env, check=True, capture_output=True)
        draft = source / "meter/draft_content.json"
        before = draft.read_bytes()
        output = self.work / "Lab's cut.json"
        title = '传感器 "A"'
        args = ("drafts/meter", "1s", "2.5s", output.name, title, "结束")
        result = self.script("long-to-short.sh", *args)
        self.assertEqual(result["title"], title)
        data = json.loads(output.read_text(encoding="utf-8"))
        text_ranges = [s["target_timerange"] for t in data["tracks"] if t["type"] == "text"
                       for s in t["segments"]]
        self.assertEqual(text_ranges, [{"start": 0, "duration": 1500000}] * 2)
        self.assertEqual(draft.read_bytes(), before)
        edited = output.read_bytes()
        self.script("long-to-short.sh", *args, success=False)
        self.assertEqual(output.read_bytes(), edited)
