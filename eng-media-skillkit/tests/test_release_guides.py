from pathlib import Path
import re
import unittest
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]


class GuideTests(unittest.TestCase):
    def test_local_links_in_extracted_guides(self):
        for name in ("README.md", "README.en.md", "docs/MAINTAINING.md", "docs/MAINTAINING.en.md"):
            guide = ROOT / name
            for link in re.findall(r"\]\(([^)]+)\)", guide.read_text(encoding="utf-8")):
                url = urlsplit(link)
                if url.scheme or not url.path:
                    continue
                with self.subTest(guide=name, link=link):
                    self.assertTrue((guide.parent / url.path).is_file())
