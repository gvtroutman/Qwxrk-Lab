import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from discovery_kits import build
from discovery_replay import ROOT, astronomy, evaluate


class DiscoveryKits(unittest.TestCase):
    plans = json.loads((ROOT/"discovery_protocol.json").read_bytes())

    def test_engineering_controls(self):
        p = self.plans["thermal"]
        self.assertEqual(sum(p["baseline"]), sum(p["candidate"]))
        for name in ("thermal", "water"):
            rows, decision = evaluate(name, self.plans[name])
            self.assertEqual(decision, "met")
            self.assertEqual(len(rows), 5)
            self.assertTrue(all((row["sensitivity_gain"] < 0) == (name == "thermal")
                                for row in rows))
            self.assertEqual(evaluate(name, dict(self.plans[name], threshold=1))[1], "not met")

    def test_negative_and_missing_windows(self):
        p = self.plans["astronomy"]
        rows, decision = evaluate("astronomy", p)
        self.assertEqual(decision, "not met")
        self.assertEqual([r["corrected_rank"] for r in rows], [None, 1, 1, None, 6])
        tied = [dict(cycle=1, phase=k, width=100, corrected=1, raw=None) for k in range(8)]
        rows, decision = astronomy(p, tied)
        self.assertEqual(decision, "insufficient coverage")
        self.assertEqual(rows[0]["corrected_rank"], 8)
        with self.assertRaises(ValueError):
            astronomy(p, tied+tied)

    def test_clean_replay_and_tamper(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root/"first")
            build(root/"second")
            for name in self.plans:
                archive = root/"first"/(name+".zip")
                self.assertEqual(archive.read_bytes(), (root/"second"/archive.name).read_bytes())
                folder = root/name
                with ZipFile(archive) as kit:
                    kit.extractall(folder)
                cmd = [sys.executable, "-E", "-s", "discovery_replay.py"]
                subprocess.run(cmd, cwd=folder, check=True)
                (folder/"results.csv").write_text("changed")
                result = subprocess.run(cmd, cwd=folder, capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(b"Changed file: results.csv", result.stderr)
