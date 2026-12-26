import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tools.pilot_report import read, report, VERSION


class PilotTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def save(self,name,**overrides):
        row = dict(format="qwxrk-pilot/1",version=VERSION,seconds=299,track="rain",
                   visit="first",system="unknown",outcome="solo",friction="none",intent="yes")
        (self.folder/name).write_text(json.dumps(row|overrides))

    def test_empty(self):
        self.assertIn("unknown",report(read(self.folder)))

    def test_repeat_and_denominators(self):
        self.save("1-first.json")
        self.save("1-return.json",visit="return")
        self.save("2-first.json",seconds=300)
        self.save("3-first.json",outcome="blocked",friction="save")
        text = report(read(self.folder))
        self.assertIn("Linked return visits — 1",text)
        self.assertIn("5 minutes — 1 of 3",text)
        self.assertIn("299.5",text)

    def test_reject(self):
        for change in (dict(nameField="private"),dict(version="old"),dict(seconds=True),
                       dict(seconds=-1),dict(visit="return"),dict(track="bogus")):
            self.save("1-first.json",**change)
            with self.assertRaises(ValueError):
                read(self.folder)

    def test_unlinked_return(self):
        self.save("3-return.json",visit="return")
        with self.assertRaises(ValueError):
            read(self.folder)

    def test_zero_seconds_does_not_meet_target(self):
        self.save("2-first.json",seconds=0)
        self.assertIn("5 minutes — 0 of 1",report(read(self.folder)))
