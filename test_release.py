import ast
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from tools.assess_release import projects, replay
from tools.package_core import check_docs
import qwxrk


def image_math_uses(source):
    """Line numbers that import or name Pillow's ImageMath, ignoring comments and strings."""
    lines = []
    for node in ast.walk(ast.parse(source)):
        names = [getattr(node, "id", ""), getattr(node, "attr", "")]
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names += [getattr(node, "module", "") or "", *(alias.name for alias in node.names)]
        if any(part in ("ImageMath", "_imagingmath") for name in names for part in name.split(".")):
            lines.append(node.lineno)
    return lines


class ReleaseTests(unittest.TestCase):
    def test_no_image_math(self):
        # CVE-2026-137940 has no fixed Pillow release. It is reachable only through ImageMath.
        # Remove this test after the pins move to a fixed version.
        for source in ("from PIL import ImageMath", "import PIL.ImageMath as m",
                       "from PIL.ImageMath import lambda_eval", "import PIL; PIL.ImageMath"):
            self.assertTrue(image_math_uses(source), source)
        self.assertFalse(image_math_uses("from PIL import Image  # ImageMath"))
        root = Path(__file__).resolve().parent
        names = (root/"core-files.txt").read_text().splitlines()
        used = {name: lines for name in names if name.endswith(".py")
                if (lines := image_math_uses((root/name).read_text(encoding="utf-8-sig")))}
        self.assertEqual(used, {}, "ImageMath is affected by CVE-2026-137940.")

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
