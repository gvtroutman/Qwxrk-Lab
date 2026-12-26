from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from scipy.stats import ttest_rel

import paired_stats
import qwxrk
import study_book
from tools.check_pairs import verify


class PairedStats(unittest.TestCase):
    def setUp(self):
        self.registry = qwxrk.builtins()
        self.project = self.registry.plugins["paired@1"].template()

    def test_paired_reference(self):
        stats = paired_stats.summarize(self.project["inputs"])
        interval = ttest_rel([48, 46, 43], [42, 44, 45]).confidence_interval()
        self.assertAlmostEqual(stats["pairs"]["ci95"][0], interval.low)
        self.assertAlmostEqual(stats["pairs"]["ci95"][1], interval.high)
        self.assertEqual(stats["dz"], .5)
        self.assertEqual(stats["sites"]["mean"], 1)
        self.assertAlmostEqual(stats["sites"]["ci95"][0], -37.1186142)
        self.assertEqual([(r["site"], r["mean"], r["direction"])
                          for r in stats["leave_one_site_out"]],
                         [("Hill", -2, True), ("Lake", 4, False)])

    def test_single_and_constant(self):
        for rows in ([["x","1",1,2]], [["x","1",1,2],["x","2",3,4]]):
            stats = paired_stats.summarize(dict(pairs=rows, unit="mL"))
            self.assertIsNone(stats["dz"])
            self.assertIsNone(stats["pairs"]["ci95"])
            self.assertIsNone(stats["sites"]["ci95"])
            self.assertFalse(stats["leave_one_site_out"])
            self.assertIn("CI unavailable", paired_stats.report(stats)[0])

    def test_zero_and_labels(self):
        stats = paired_stats.summarize(dict(unit="<svg onload=alert(1)>",
            pairs=[["<script>","1",0,1],["x","1",1,0]]))
        self.assertEqual(stats["dz"], 0)
        self.assertTrue(all(r["direction"] for r in stats["leave_one_site_out"]))
        page, text = paired_stats.report(stats)
        self.assertNotIn("<script>", page)
        self.assertNotIn("<svg onload", page)
        self.assertIn("sign changed", text)

    def test_old_files_and_exports(self):
        for name in ("paired", "paired-null", "paired-outlier"):
            raw = (Path(__file__).parent/f"examples/{name}.qwxrk").read_bytes()
            p = qwxrk.decode(raw)
            self.assertEqual(self.registry.process(p, True)["status"], "match")
        with TemporaryDirectory() as temp:
            books = study_book.Books(Path(temp))
            key = books.run("new", self.registry, self.project)["book"]
            entries = books.read(key)
            raw = study_book.package(entries)
            self.assertTrue(verify(BytesIO(raw)))
            with ZipFile(BytesIO(raw)) as z:
                self.assertEqual(json.loads(z.read("analysis/0001.json"))["dz"], .5)
                self.assertIn(b"95% CI", z.read("notebook.md"))
                self.assertIn(b"paired-report", z.read("notebook.html"))
                self.assertNotIn(b"ci95", z.read("projects/0001.qwxrk"))
            bad = dict(self.project,expected={"incorrect": True})
            key = books.run("new", self.registry, bad)["book"]
            self.assertNotIn("paired-report", study_book.render(books.read(key))[0])
