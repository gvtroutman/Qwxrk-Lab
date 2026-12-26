from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import launch
from tools.package_core import check_public_path


class LauncherTests(unittest.TestCase):
    def test_offline_upgrade_and_recovery(self):
        import sqlite3
        from contextlib import closing
        with tempfile.TemporaryDirectory() as folder, patch.object(launch, "setup") as setup:
            source, backup, restored = (Path(folder)/s for s in ("data", "private copy", "restored"))
            (source/"notes").mkdir(parents=True)
            (source/"worker.key").write_bytes(b"fake")
            with closing(sqlite3.connect(source/"research.sqlite")) as db:
                db.execute("CREATE TABLE runs AS SELECT 42 AS value")
                db.commit()
            self.assertEqual(launch.main(["--backup", str(source), str(backup)]), 0)
            self.assertEqual(launch.main(["--restore", str(backup), str(restored)]), 0)
            self.assertTrue((restored/"notes").is_dir())
            with closing(sqlite3.connect(restored/"research.sqlite")) as db:
                self.assertEqual(db.execute("SELECT value FROM runs").fetchone(), (42,))
            self.assertEqual(launch.main(["--restore", str(backup), str(source)]), 1)
            (backup/"files"/"worker.key").write_bytes(b"changed")
            self.assertEqual(launch.main(["--restore", str(backup), str(restored)+"2"]), 1)
            self.assertFalse(Path(str(restored)+"2").exists())
            self.assertEqual((source/"worker.key").read_bytes(), b"fake")
            self.assertEqual(launch.main(["--backup", str(source), str(source/"nested")]), 1)
            setup.assert_not_called()

    def test_diagnostic_never_installs(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/"requirements.txt").touch()
            (root/"field.py").touch()
            with patch.multiple(launch,ROOT=root,REQUIREMENTS=root/"requirements.txt",
                                PYTHON=root/"missing"), patch("launch.subprocess.run") as run:
                with self.assertRaisesRegex(ValueError,"No local environment"):
                    launch.setup(doctor=True)
                run.assert_not_called()

    def test_diagnostic_mismatch(self):
        with patch.object(launch,"PYTHON",Path(sys.executable)), patch.object(launch,"call",side_effect=[0,2]) as run:
            with self.assertRaisesRegex(ValueError,"versions differ"):
                launch.setup(doctor=True)
            self.assertEqual(run.call_count,2)

    def test_repair_and_verify_do_not_launch_dashboard(self):
        with patch.object(launch,"PYTHON",Path(sys.executable)), patch.object(launch,"call",return_value=0) as run:
            self.assertEqual(launch.main(["--repair"]),0)
            calls=[c.args for c in run.call_args_list]
            self.assertTrue(any("--force-reinstall" in c for c in calls))
            self.assertIn(("beta_check.py",),calls)
            self.assertFalse(any("field.py" in c for c in calls))

    def test_reject_combined_options(self):
        with patch.object(launch,"setup") as setup:
            self.assertEqual(launch.main(["--doctor","--verify"]),2)
            setup.assert_not_called()

    def test_sensitive_files(self):
        for name in ("data/test.json","examples/DATA/a.json","secrets/ai.local.json","worker.key",
                     "private-reviews/test.md","a/.env.dev","../x","notes.sqlite-wal",".venv/file.py"):
            with self.subTest(name=name),self.assertRaises(ValueError):
                check_public_path(name)
        check_public_path("examples/paired.qwxrk")
