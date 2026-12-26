from copy import deepcopy
import json
import unittest

import qwxrk
from tess_holdout import ROOT, STUDY, summarize


class HoldoutTests(unittest.TestCase):
    def test_archived_result(self):
        data = json.loads((STUDY/"events.json").read_bytes())
        rows, result = summarize(data)
        self.assertEqual(result, json.loads((STUDY/"summary.json").read_bytes()))
        self.assertEqual([r["corrected_rank"] for r in rows], [None, None, None, 10])
        self.assertEqual(rows[-1]["raw_rank"], 11)
        self.assertEqual(result["decision"], "insufficient coverage")
        self.assertEqual(result["difference_ppm"], -36.15)
        self.assertEqual((result["paired"], result["eligible"]), (2, 1))

    def test_replay_and_reject_selection(self):
        reg = qwxrk.builtins()
        p = qwxrk.decode((ROOT/"examples/holdout.qwxrk").read_bytes())
        self.assertEqual(reg.process(p, True)["status"], "match")
        edited = deepcopy(p)
        edited["expected"]["decision"] = "met"
        self.assertEqual(reg.process(edited, True)["status"], "mismatch")
        p["inputs"]["events"].pop()
        with self.assertRaisesRegex(ValueError, "complete Sector 11"):
            reg.process(p, True)

    def test_coverage_precedes_rank(self):
        events = [dict(width=100, phase=k, cycle=c, corrected=10-k, raw=None)
                  for c in range(3) for k in range(8)]
        self.assertEqual(summarize(dict(events=events))[1]["decision"], "met")
        events[0]["corrected"] = -1
        self.assertEqual(summarize(dict(events=events))[1]["decision"], "not met")
        events.pop()
        self.assertEqual(summarize(dict(events=events))[1]["decision"], "insufficient coverage")
