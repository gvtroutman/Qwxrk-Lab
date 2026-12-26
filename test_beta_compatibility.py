from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import contextlib
import io
import json

import launch
import qwxrk
from tools.assess_release import PREVIOUS

ROOT = Path(__file__).resolve().parent


class Compatibility(TestCase):
    def test_all_prior_fixtures(self):
        # Canonical hashes from checksum-verified beta.1 through beta.8 ZIPs.
        manifest = json.loads((ROOT/"compatibility.json").read_bytes())
        self.assertEqual(set(manifest), set(PREVIOUS))
        engine = qwxrk.builtins()
        matched = set()
        for version, rows in manifest.items():
            self.assertTrue(rows)
            for path, expected in rows.items():
                with self.subTest(version=version, path=path):
                    project = qwxrk.decode((ROOT/path).read_bytes())
                    self.assertEqual(sha256(qwxrk.encode(project)).hexdigest(), expected)
                    if expected not in matched:
                        self.assertEqual(engine.process(project, True)["status"], "match")
                        matched.add(expected)
        self.assertEqual(len(matched), 21)

    def test_upgrade_and_rollback(self):
        from study_book import Books
        with TemporaryDirectory() as temp:
            base = Path(temp)
            old, new, backup = base/"old", base/"new", base/"backup"
            old.mkdir()
            new.mkdir()
            engine = qwxrk.builtins()
            books = Books(old)
            key = books.run("new", engine, engine.plugins["paired@1"].template())["book"]
            books.note(key, dict(kind="Conclusion", text="synthetic"))
            args = ["--upgrade", str(old), str(backup)]
            with patch.object(launch, "ROOT", new), patch.object(launch, "setup") as setup, patch.object(launch, "call"):
                setup.side_effect = ValueError("synthetic verification failure")
                self.assertEqual(launch.main(args), 1)
                self.assertFalse(backup.exists())
                setup.side_effect = None
                self.assertEqual(launch.main(args), 0)
                self.assertEqual(launch.main(args), 1)
                self.assertEqual(launch.main(["--restore", str(backup), str(base/"rollback")]), 0)
            for root in (new/"data", base/"rollback"):
                self.assertEqual(Books(root).read(key), books.read(key))
                self.assertEqual(engine.process(Books(root).read(key)[0]["project"], True)["status"], "match")

    def test_report_is_offline_and_redacted(self):
        with TemporaryDirectory() as temp, patch.object(launch,"PYTHON", Path(temp)/"missing"):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), patch.object(launch,"setup") as setup:
                self.assertEqual(launch.main(["--report"]), 1)
                setup.assert_not_called()
            self.assertEqual(json.loads(out.getvalue())["status"], "missing")
            self.assertNotIn(temp, out.getvalue())
