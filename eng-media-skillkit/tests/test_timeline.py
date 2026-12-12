import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "lab-demo-edit"


def run_timeline(source, output):
    return subprocess.run(
        [sys.executable, "scripts/timeline.py", str(source), "--srt", str(output)],
        cwd=SKILL, capture_output=True,
    )


class TimelineTests(unittest.TestCase):
    def test_redirected_timeline_keeps_non_ascii_filenames(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "shots.csv", Path(folder) / "demo.srt"
            source.write_text("source,in,out,caption\n采样①.mp4,0,1.2,读数稳定\n",
                              encoding="utf-8-sig")
            run = subprocess.run(
                [sys.executable, "scripts/timeline.py", str(source), "--srt", str(output)],
                cwd=SKILL, env={**os.environ, "PYTHONIOENCODING": "cp1252"}, capture_output=True,
            )
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("采样①.mp4", run.stdout.decode("utf-8"))
            self.assertIn("读数稳定", output.read_text(encoding="utf-8"))

    def test_documented_examples_keep_the_silent_shot(self):
        for guide in (SKILL / "SKILL.md", SKILL / "references" / "guide.en.md"):
            with self.subTest(guide=guide.name), tempfile.TemporaryDirectory() as folder:
                command = re.search(
                    r"`python scripts/timeline\.py (\S+) --srt demo\.srt`",
                    guide.read_text(encoding="utf-8"),
                )
                self.assertIsNotNone(command)
                output = Path(folder) / "demo.srt"
                run = run_timeline(command.group(1), output)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertEqual(len(run.stdout.splitlines()), 3)
                cues = output.read_text(encoding="utf-8").strip().split("\n\n")
                self.assertEqual([cue.splitlines()[:2] for cue in cues], [
                    ["1", "00:00:00,000 --> 00:00:02,500"],
                    ["2", "00:00:03,750 --> 00:00:07,500"],
                ])

    def test_unclosed_caption_rejects_the_entire_shot_list(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "shots.csv", Path(folder) / "demo.srt"
            source.write_text(
                'source,in,out,caption\nfirst.mp4,0,1,"open caption\n'
                'second.mp4,0,2,closing shot\n', encoding="utf-8",
            )
            run = run_timeline(source, output)
            self.assertNotEqual(run.returncode, 0)
            self.assertFalse(output.exists())

    def test_valid_multiline_caption_and_quoted_comma(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "shots.csv", Path(folder) / "demo.srt"
            source.write_text(
                'source,in,out,caption\nrecording.mp4,8,9.25,"Line one,\nline two"\n',
                encoding="utf-8",
            )
            run = run_timeline(source, output)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(output.read_text(encoding="utf-8"),
                             "1\n00:00:00,000 --> 00:00:01,250\nLine one,\nline two\n\n")


if __name__ == "__main__":
    unittest.main()
