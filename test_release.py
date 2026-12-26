from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from tools.assess_release import projects, replay
from tools.package_core import check_docs
import qwxrk


class ReleaseTests(unittest.TestCase):
    def test_manual_in_package(self):
        files = set(Path(__file__).with_name("core-files.txt").read_text().splitlines())
        check_docs(files)
        with self.assertRaisesRegex(ValueError, "station.md"):
            check_docs(files-{"thermal_lab/station.md"})

    def test_prior_archive_needs_matching_checksum_and_result(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder/"qwxrk-lab-old.zip"
            registry = qwxrk.builtins()
            project = registry.plugins["grid@1"].template()
            project["expected"] = {}
            with ZipFile(path,"w") as archive:
                archive.writestr("project.qwxrk",qwxrk.encode(project))
                archive.writestr("plugin.py","raise RuntimeError()")
            sums = folder/"SHA256SUMS-old.txt"
            sums.write_text("incorrect")
            with self.assertRaisesRegex(ValueError,"checksum"):
                projects(folder,"old")
            sums.write_text(f"{sha256(path.read_bytes()).hexdigest()}  {path.name}")
            with self.assertRaisesRegex(ValueError,"Replay failed"):
                replay(registry,projects(folder,"old"))
