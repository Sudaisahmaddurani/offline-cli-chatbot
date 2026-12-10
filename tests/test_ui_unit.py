import unittest
from src.ui import CleanConsole


class TestCleanConsole(unittest.TestCase):
    def test_static_clean_layout_without_ansi(self) -> None:
        ui = CleanConsole(width=64, color=False)
        hdr = ui.header("DEVCHAT", "offline · 68 packs")
        self.assertIn("DEVCHAT", hdr)
        self.assertIn("offline · 68 packs", hdr)
        self.assertNotIn("\033[", hdr)

        out = ui.reply("Line one\nLine two", tag="cli")
        self.assertIn("DEVCHAT  [cli]", out)
        self.assertIn("  Line one", out)
        self.assertIn("  Line two", out)


if __name__ == "__main__":
    unittest.main()
