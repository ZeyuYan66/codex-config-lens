import io
from contextlib import redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "slack-gif-creator"


class GifTimingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from PIL import Image, ImageSequence
            import numpy
        except ImportError as exc:
            raise unittest.SkipTest("GIF examples require Pillow and NumPy") from exc
        sys.path.insert(0, str(SKILL))
        try:
            from core.gif_builder import GIFBuilder
            from core.validators import validate_gif
        finally:
            sys.path.pop(0)
        cls.Image = Image
        cls.ImageSequence = ImageSequence
        cls.builder = GIFBuilder
        cls.validate = staticmethod(validate_gif)

    def test_preview_and_full_export_preserve_original_reading_holds(self):
        source = self.builder(width=160, height=160, fps=15)
        for color, count in (("red", 6), ("green", 12), ("blue", 18)):
            source.add_frames([self.Image.new("RGB", (160, 160), color)] * count)

        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            for emoji, side in ((True, 128), (False, 160)):
                target = Path(folder) / f"signal-{side}.gif"
                info = source.save(target, optimize_for_emoji=emoji, remove_duplicates=not emoji)
                with self.Image.open(target) as encoded:
                    self.assertEqual(encoded.size, (side, side))
                    self.assertEqual(encoded.info["loop"], 0)
                    delays = [frame.info["duration"]
                              for frame in self.ImageSequence.Iterator(encoded)]
                self.assertEqual(delays, [400, 800, 1200])
                self.assertEqual(info["frame_count"], len(delays))
                self.assertEqual(info["duration_seconds"], 2.4)
                self.assertEqual(len(source.frames), 36)
                self.assertEqual((source.width, source.height), (160, 160))

    def test_fractional_frame_delays_and_format_detection(self):
        source = self.builder(width=128, height=128, fps=15)
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            path = Path(folder) / "indicator.gif"
            for i in range(15):
                frame = self.Image.new("RGB", (128, 128), "red" if i % 2 else "blue")
                source.add_frame(frame)
            result = source.save(path)
            self.assertEqual(result["duration_seconds"], 1.0)
            self.assertEqual(result["fps"], 15.0)
            frame.save(path, format="PNG")
            self.assertFalse(self.validate(path, verbose=False)[0])
