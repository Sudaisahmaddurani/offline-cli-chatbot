"""Unit tests for /port, /hash, and /audit in DEVCHAT."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

BOT_PATH = Path(__file__).resolve().parent.parent / "bot.py"


def load_bot():
    spec = importlib.util.spec_from_file_location("devchat_bot_test", BOT_PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestDevchatCommands(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bot = load_bot()

    def test_port_lookup(self) -> None:
        self.assertIn("HTTPS", self.bot.lookup_port_service("443"))
        self.assertIn("22", self.bot.lookup_port_service("ssh"))
        self.assertIn("No built-in port match", self.bot.lookup_port_service("99999_none"))

    def test_hash_inspector(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            f = root / "sample.txt"
            f.write_bytes(b"devchat hash test\n")
            out = self.bot.inspect_file_hash(root, "sample.txt")
            self.assertIn("SHA-256", out)
            self.assertIn("Shannon Entropy", out)
            self.assertIn("File not found", self.bot.inspect_file_hash(root, "missing.txt"))

    def test_audit_scanner(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            d = root / "data" / "pack"
            d.mkdir(parents=True)
            entry = [{"tag": "t1", "keywords": ["k1"], "responses": ["r1"]}]
            (d / "ok.json").write_text(json.dumps(entry), encoding="utf-8")
            self.assertIn("passed", self.bot.run_repo_audit(root))

            (d / "dup.json").write_text(json.dumps(entry), encoding="utf-8")
            (d / "bad.json").write_text("{bad", encoding="utf-8")
            dirty = self.bot.run_repo_audit(root)
            self.assertIn("duplicate tag", dirty)
            self.assertIn("bad.json", dirty)


if __name__ == "__main__":
    unittest.main()
