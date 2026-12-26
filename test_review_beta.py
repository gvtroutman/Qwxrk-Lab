import csv
from pathlib import Path
import tempfile
import unittest

from tools.review_beta import FIELDS, VERSION, outcomes, summary, verify_archives


class PilotReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.row = dict(zip(FIELDS, ("1", VERSION, "rain", "linux", "unassisted",
                                     "80", "match", "method", "none")))

    def report(self, *rows):
        path = self.folder / "pilot.csv"
        with path.open("w", newline="", encoding="utf8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        return "\n".join(summary(outcomes(path)))

    def test_empty(self):
        report = self.report()
        self.assertIn("Keep the beta open", report)
        self.assertIn("unknown", report)
        self.assertNotIn("0 of 0", report)

    def test_reject_duplicate_version_invalid_time_and_free_text(self):
        for change in (dict(id="01"), dict(version="old"), dict(seconds="-3"),
                       dict(save="failed"), dict(system="private notes")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.report(self.row, dict(self.row, id="2") | change)

    def test_unobserved_replay_excluded_and_timing_aggregated(self):
        report = self.report(self.row, dict(self.row, id="2", seconds="100", replay="untested"))
        self.assertIn("1 of 1 attempted", report)
        self.assertIn("90 seconds", report)
        self.assertIn("Ready for maintainer review", report)

    def test_replay_is_not_method_review(self):
        self.assertIn("Keep the beta open", self.report(dict(self.row, review="none")))

    def test_blockers_override_success(self):
        for change in (dict(blocker="open"), dict(blocker="unknown"),
                       dict(replay="mismatch"), dict(replay="blocked")):
            report = self.report(self.row, dict(self.row, id="2") | change)
            self.assertIn("Keep the beta open", report)

    def test_changed_archive_fails_before_reading_contents(self):
        for kind in ("site", "lab"):
            (self.folder / f"qwxrk-{kind}-{VERSION}.zip").write_bytes(b"changed")
        (self.folder / "SHA256SUMS.txt").write_text("original")
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            verify_archives(self.folder)
