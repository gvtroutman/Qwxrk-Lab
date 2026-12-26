import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from agent_api import Lab

ROOT = Path(__file__).resolve().parent
SPEC = dict(lab="water", metric="percent", setting=35, op="ge", target=70, seed=43)


class AgentTests(unittest.TestCase):
    def test_default_access(self):
        lab = Lab()
        self.assertNotIn("save_project", lab.tools)
        self.assertNotIn("browse_questions", lab.tools)
        with self.assertRaises(ValueError):
            lab.browse_questions("rStation")
        with patch("networks.browse", return_value={"items": []}) as browse:
            Lab(networks=True).browse_questions("rStation")
            browse.assert_called_once_with("rStation", 1)

    def test_all_labs(self):
        lab = Lab()
        for name, spec in lab.catalog()["labs"].items():
            with self.subTest(name=name):
                result = lab.simulate(name, spec["metrics"][0], spec["settings"][0], "ge", 0, 1234)
                self.assertEqual(lab.review(result["project"])["replay"], "match")

    def test_replay_and_challenge(self):
        lab = Lab()
        run = lab.simulate(**SPEC)
        p = run["project"]
        self.assertEqual(run["sha256"], lab.inspect_project(p)["sha256"])
        self.assertEqual(run["result"]["count"], 128)
        for change in [dict(setting=10), dict(seed=42)]:
            alternate = lab.challenge(p, change)
            self.assertEqual(alternate["comparison"]["parent"], run["sha256"])
            self.assertEqual(alternate["project"]["revision"], 2)
            self.assertEqual(lab.review(alternate["project"])["replay"], "match")
            self.assertEqual(p["inputs"], SPEC)
        for change in [dict(seed=43), dict(seed=4,setting=10), dict(target=30)]:
            with self.assertRaises(ValueError):
                lab.challenge(p, change)
        p["expected"]["count"] = 9
        self.assertEqual(lab.review(p)["replay"], "mismatch")
        with self.assertRaises(ValueError):
            lab.challenge(p, dict(seed=44))

    def test_invalid_simulation(self):
        lab = Lab()
        for bad in [dict(seed=True), dict(seed=-1), dict(seed=10**9), dict(lab="bad"),
                    dict(setting=False), dict(setting=0), dict(target=True), dict(op="gt")]:
            with self.assertRaises(ValueError):
                lab.simulate(**{**SPEC, **bad})

    def test_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            lab = Lab(tmp)
            p = lab.new_project("paired@1")
            for name in ["../bad.qwxrk", "x/y.qwxrk", "NUL.qwxrk", "file.py", "a:b.qwxrk"]:
                with self.assertRaises(ValueError):
                    lab.save_project(name, p)
            lab.save_project("a.qwxrk", p)
            with self.assertRaises(ValueError):
                lab.save_project("a.qwxrk", p)
            self.assertEqual(lab.list_projects()["files"], ["a.qwxrk"])
            self.assertEqual(lab.load_project("a.qwxrk")["project"], p)

    def test_cli(self):
        def call(tool, params):
            return subprocess.run([sys.executable, ROOT/"qwxrk.py", "agent", tool, "-"],
                                  input=json.dumps(params), text=True, capture_output=True)
        result = call("simulate", SPEC)
        self.assertEqual(result.returncode, 0, result.stderr)
        p = json.loads(result.stdout)["project"]
        self.assertEqual(call("review", dict(project=p)).returncode, 0)
        p["expected"]["hits"] = -1
        self.assertEqual(call("review", dict(project=p)).returncode, 1)
        self.assertEqual(call("save_project", {}).returncode, 2)
