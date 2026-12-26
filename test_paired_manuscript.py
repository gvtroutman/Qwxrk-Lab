from io import BytesIO
import json
import unittest
from zipfile import ZipFile
from xml.etree import ElementTree
from hashlib import sha256

import paired_manuscript as m
import qwxrk


class DraftTests(unittest.TestCase):
    def setUp(self):
        self.p = qwxrk.builtins().plugins["paired@1"].template()
        self.p["expected"] = qwxrk.paired(self.p["inputs"])
        self.p["notes"] = "DO-NOT-EXPORT"
        self.entries = [dict(kind="computed",project=self.p),dict(kind="Conclusion",text="PRIVATE")]
        self.options = dict(version=2,source="Synthetic example",palette="mono")

    def test_summary(self):
        with ZipFile(BytesIO(m.build(self.entries,self.options))) as z:
            self.assertEqual(set(z.namelist()),{"manuscript.md","figure-1.svg","software.bib","provenance.json"})
            record=json.loads(z.read("provenance.json"))
            self.assertEqual(record["dz"],.5)
            for name,digest in record["files"].items():
                self.assertEqual(sha256(z.read(name)).hexdigest(),digest)
            for name in z.namelist():
                for value in (b"Hill",b"Lake",b"PRIVATE",b"DO-NOT-EXPORT"):
                    self.assertNotIn(value,z.read(name))
            self.assertIn(b"#202020",z.read("figure-1.svg"))
            self.assertIn(b"95% CI",z.read("manuscript.md"))

    def test_invalid(self):
        for update in [dict(source=" "),dict(version=1),dict(palette="other")]:
            with self.assertRaises(ValueError):
                m.build(self.entries,dict(self.options,**update))
        self.p["expected"]["mean_change"]=22
        with self.assertRaisesRegex(ValueError,"differs"):
            m.build(self.entries,self.options)
        for kind in ("mismatch","failed"):
            self.entries[0]["kind"]=kind
            with self.assertRaisesRegex(ValueError,"successful"):
                m.build(self.entries,self.options)

    def test_single(self):
        self.p["inputs"]=dict(pairs=[["X","01",0,0]],unit="<g> & x")
        self.p["expected"]=qwxrk.paired(self.p["inputs"])
        with ZipFile(BytesIO(m.build(self.entries,self.options))) as z:
            ElementTree.fromstring(z.read("figure-1.svg"))
            self.assertIn(b"CI unavailable",z.read("manuscript.md"))
            self.assertIn(b"undefined",z.read("manuscript.md"))

    def test_optional_documents(self):
        try:
            import manuscript_render
        except ImportError:
            with self.assertRaisesRegex(ValueError,"requirements-manuscript"):
                m.build(self.entries,dict(self.options,office=True))
            return
        with ZipFile(BytesIO(m.build(self.entries,dict(self.options,office=True)))) as z:
            self.assertTrue(z.read("manuscript.pdf").startswith(b"%PDF"))
            with ZipFile(BytesIO(z.read("manuscript.docx"))) as word:
                self.assertIn(b"Methods",word.read("word/document.xml"))
                self.assertIn("word/media/image1.png",word.namelist())
