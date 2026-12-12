"""Exercise the actual FFmpeg commands in the two editing guides."""

import json
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "skills"


def recipe(guide, output):
    text = (SKILLS / guide).read_text(encoding="utf-8").replace("\\\n", " ")
    line = next(line for line in text.splitlines()
                if line.startswith("ffmpeg ") and line.endswith(" " + output)
                and "libx264" in line)
    return shlex.split(line)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg and FFprobe")
class EditingTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.run_tool("ffmpeg", "-f", "lavfi", "-i", "color=blue:s=540x960:r=25:d=1",
                      "-an", "-c:v", "libx264", "phone.mp4")

    def run_tool(self, program, *args):
        result = subprocess.run([program, "-v", "error", *args], cwd=self.root,
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def streams(self, output):
        data = self.run_tool("ffprobe", "-show_streams", "-of", "json", output)
        return {stream["codec_type"]: stream for stream in json.loads(data)["streams"]}

    def test_portrait_preview_has_even_dimensions_and_full_duration(self):
        (self.root / "out").mkdir()
        (self.root / "phone.mp4").rename(self.root / "out/video.mp4")
        for target in ("out/video-twitter.mp4", "out/video-linkedin.mp4"):
            with self.subTest(target=target):
                self.run_tool(*recipe("ffmpeg/SKILL.md", target))
                video = self.streams(target)["video"]
                self.assertEqual(video["width"] % 2, 0)
                self.assertEqual(video["height"] % 2, 0)
                self.assertEqual(video["display_aspect_ratio"], "9:16")
                self.assertAlmostEqual(float(video["duration"]), 1, delta=0.04)

    def test_join_normalizes_phone_footage_and_preserves_audio_timing(self):
        self.run_tool("ffmpeg", "-f", "lavfi", "-i", "color=red:s=640x360:r=30:d=2",
                      "-f", "lavfi", "-i", "sine=frequency=480:duration=2:sample_rate=48000",
                      "-c:v", "libx264", "-c:a", "aac", "wide.mp4")
        command = recipe("ffmpeg/SKILL.md", "joined.mp4")
        self.assertEqual(command, recipe("video-edit/references/operations.md", "joined.mp4"))
        self.run_tool(*command)
        streams = self.streams("joined.mp4")
        self.assertEqual(int(streams["video"]["nb_frames"]), 90)
        for kind in ("audio", "video"):
            self.assertAlmostEqual(float(streams[kind]["duration"]), 3, delta=0.05)
