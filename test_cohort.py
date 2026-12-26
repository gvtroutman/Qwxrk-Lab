from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.cohort import FIELDS, events, report


class CohortTests(unittest.TestCase):
    def load(self, *rows, header=",".join(FIELDS)):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"cohort.csv"
            path.write_text("\n".join((header, *rows))+"\n", encoding="utf8")
            return events(path)

    def test_empty_claims_nothing(self):
        text = report(self.load(), {})
        self.assertIn("| Independent testers | 0 | 25 |", text)
        self.assertIn("rates are unknown", text)

    def test_counts_only_verified_and_distinct(self):
        rows = self.load(
            "1,2026-01-05,invited,thermal,reported", "2,2026-01-05,invited,water,reported",
            "3,2026-01-05,invited,water,reported", "3,2026-01-06,declined,water,reported",
            "1,2026-01-07,recalculation,thermal,verified", "1,2026-01-08,reproduction,thermal,verified",
            "1,2026-01-09,reproduction,thermal,verified", "2,2026-01-09,reproduction,water,reported")
        text = report(rows, {("1", "first"): {}, ("1", "return"): {}})
        for line in ("| Independent testers | 1 | 25 |", "| Returning researchers | 1 | 10 |",
                     "| Independent reproductions | 1 | 5 |", "took part — 1 of 3",
                     "Declined — 1", "Verified recalculations — 1.", "Waiting for verification — 1"):
            self.assertIn(line, text)

    def test_rejects_identities_and_bad_rows(self):
        for row in ("Ada,2026-01-05,invited,thermal,reported", "1,2026-01-05,download,thermal,reported",
                    "1,2999-01-05,review,thermal,verified", "1,soon,review,thermal,verified",
                    "1,2026-01-05,review,thermal,verified,ada@example.org"):
            with self.subTest(row), self.assertRaises(ValueError):
                self.load(row)
        with self.assertRaises(ValueError):
            self.load(header="name,"+",".join(FIELDS))
        with self.assertRaises(ValueError):
            self.load(*["1,2026-01-05,review,thermal,verified"]*2)


if __name__ == "__main__":
    unittest.main()
