"""Integrity tests for github.com/ceminson profile README and dual-theme assets."""
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestProfileIntegrity(unittest.TestCase):
    def test_zero_broken_local_assets_and_valid_svg_png(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        assets = set(re.findall(r'(?:src|srcset)="(assets/[^"]+)"', readme))
        self.assertGreaterEqual(len(assets), 20)
        for rel in sorted(assets):
            p = ROOT / rel
            self.assertTrue(p.exists(), f"Missing asset: {rel}")
            if p.suffix == ".svg":
                ET.fromstring(p.read_text(encoding="utf-8"))
            elif p.suffix == ".png":
                self.assertEqual(p.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")

    def test_zero_private_emynus_404_links(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("github.com/ceminson/emynus", readme)
        self.assertIn("ceminson.github.io/divan-i-humayun/", readme)
        self.assertIn("ceminson.github.io/kvkk-ai-guard/", readme)
        self.assertIn("emanetarsiv.com/tarih/", readme)


if __name__ == "__main__":
    unittest.main()
