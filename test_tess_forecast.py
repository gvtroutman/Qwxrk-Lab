import json
from pathlib import Path
import unittest
import qwxrk
from tess_forecast import summarize


class ForecastTests(unittest.TestCase):
    def setUp(self):
        self.project=json.loads((Path(__file__).parent/"examples/forecast.qwxrk").read_bytes())
        self.data=self.project["inputs"]

    def test_frozen(self):
        registry=qwxrk.builtins()
        self.assertEqual(registry.process(self.project,True)["status"],"match")
        self.data["events"][0]["corrected"]=0
        with self.assertRaises(ValueError):
            registry.process(self.project,True)

    def test_controls(self):
        s=summarize(self.data)
        self.assertEqual(s["primary"],dict(predicted=105.9,control=.5,difference=105.4,counts=[3,3]))
        self.assertEqual(s["cycles"],[31,32,34])
        self.assertEqual(s["matched"]["omissions"],[18.3,66.4,101.5])
        self.assertEqual(s["matched"]["percentiles"],[-16.8,149.6])
        self.assertEqual(s["matched"]["resamples"],27)
        self.assertEqual([s[key]["difference"] for key in ("raw","narrow","wide")],[47.7,70.4,88.2])
        self.assertEqual(len(s["phases"]),16)

    def test_negative_and_incomplete(self):
        for row in self.data["events"]:
            if row["phase"]==0 and row["corrected"] is not None:
                row["corrected"]=-10
        self.assertEqual(summarize(self.data)["outcome"],"fail")
        self.data["events"]=[r for r in self.data["events"] if r["cycle"]!=31]
        self.assertEqual(summarize(self.data)["outcome"],"insufficient coverage")
