import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from check import check

BASE = Path(__file__).resolve().parent


class Practice(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((BASE / "inventory.json").read_text())

    def test_stale_then_fixed(self):
        self.assertEqual(check(self.data), ["worker-2"])
        self.data["observed"][1]["release"] = "2.4.2"
        self.assertEqual(check(self.data), [])

    def test_missing_and_extra(self):
        self.data["observed"][1]["name"] = "worker-3"
        self.assertEqual(check(self.data), ["worker-2", "worker-3"])

    def test_duplicate(self):
        self.data["observed"] *= 2
        with self.assertRaises(ValueError):
            check(self.data)

    def run_tool(self, *args):
        return subprocess.run(args, cwd=BASE, capture_output=True, text=True, timeout=20)

    def test_shell(self):
        result = self.run_tool("sh", "report.sh", "events.log")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "errors=3 affected_jobs=2")

    def test_wrapper(self):
        self.assertEqual(self.run_tool("bash", "verify.sh", "events.log", "inventory.json").returncode, 1)
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "sample log"
            log.write_text("bad row\n")
            self.assertEqual(self.run_tool("bash", "verify.sh", log, "inventory.json").returncode, 2)
            log.write_text("09:00 api OK job-01\n")
            inventory = Path(tmp) / "snapshot.json"
            inventory.write_text("{}")
            self.assertEqual(self.run_tool(sys.executable, "check.py", inventory).returncode, 2)
            self.data["observed"][1]["release"] = "2.4.2"
            inventory.write_text(json.dumps(self.data))
            self.assertEqual(self.run_tool("bash", "verify.sh", log, inventory).returncode, 0)

    @unittest.skipUnless(shutil.which("node"), "optional Node runtime")
    def test_node(self):
        self.assertEqual(self.run_tool("node", "summarize.mjs", "events.log").stdout.strip(),
                         "errors=3 affected_jobs=2")

    @unittest.skipUnless(shutil.which("pwsh"), "optional PowerShell runtime")
    def test_pwsh(self):
        result = self.run_tool("pwsh", "-NoProfile", "-File", "./report.ps1", "-LogPath", "events.log")
        self.assertEqual(result.stdout.strip(), "errors=3 affected_jobs=2")
