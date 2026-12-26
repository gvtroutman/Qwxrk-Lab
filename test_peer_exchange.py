"""Two local installations exchanging only portable data."""
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from evidence_log import Journal
from peer_exchange import exchange, kit
import qwxrk


class Exchange(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.author, self.reader = qwxrk.builtins(), qwxrk.builtins()
        self.folder = Path(temp.name)/"author"
        self.author.journal = Journal(self.folder)
        self.reader.journal = Journal(Path(temp.name)/"reader")
        p = self.author.plugins["paired@1"].template()
        run = self.author.process(p,True)
        self.project = dict(p,expected=run["result"])
        self.key = run["sha256"]
        self.fields = dict(reviewer="Test reader", disclosure="Synthetic", reference="Example 1",
                           assessment="Check site dependence", proposal="Compare site means",
                           decision="Request revision")

    def send(self,action,**fields):
        return exchange(self.author.journal,dict(action=action,project=self.key,**fields))

    def review(self):
        self.reader.process(self.project,True)
        return exchange(self.reader.journal,dict(action="write",project=self.key,**self.fields))

    def test_exchange(self):
        self.author.journal.annotate(self.key, dict(kind="correction",note="Private",citation="Ref",reviewer="Local"))
        with ZipFile(BytesIO(kit(self.author.journal,self.project))) as z:
            self.assertEqual(set(z.namelist()),{"study.qwxrk","README.txt"})
            self.assertEqual(qwxrk.decode(z.read("study.qwxrk")),self.project)
            self.assertIn(self.key.encode(),z.read("README.txt"))
        report=self.review()
        self.assertNotIn("Hill",json.dumps(report))
        self.assertEqual(self.send("preview",raw=json.dumps(report)),report)
        self.assertEqual(self.author.journal.history(self.key)["total"],2)
        history=self.send("import",report=report)
        self.assertTrue(history["needsReview"])
        self.assertNotIn("match",history["counts"])
        self.author.journal=Journal(self.folder)
        with self.assertRaisesRegex(ValueError,"already"):
            self.send("import",report=report)
        reply=dict(review=history["events"][0]["review"],author="Test author",response="Revise weighting.")
        self.send("respond",**reply)
        with self.assertRaises(ValueError):
            self.send("respond",**reply)
        self.author.process(self.project,True)
        self.assertTrue(self.author.journal.history(self.key)["needsReview"])
        child=dict(self.project,revision=2,parent=self.key)
        child_id=self.author.process(child,True)["sha256"]
        self.assertFalse(self.author.journal.history(child_id)["needsReview"])
        with self.assertRaises(ValueError):
            exchange(self.author.journal,dict(project=child_id,action="import",report=report))

    def test_rejections(self):
        with self.assertRaisesRegex(ValueError,"Replay"):
            self.send("write",**self.fields)
        report=self.review()
        for update in (dict(extra=1),dict(disclosure=""),dict(outcome="mismatch"),dict(expected="0"*64),
                       dict(observed="not a hash"),dict(decision="match"),dict(assessment="x"*2001)):
            with self.assertRaises(ValueError):
                self.send("import",report=dict(report,**update))
        with self.assertRaises(ValueError):
            self.send("preview",raw='{"decision":0,"decision":1}')
        with self.assertRaises(ValueError):
            self.send("respond",review="0"*64,author="X",response="Y")
        self.assertEqual(self.author.journal.history(self.key)["total"],1)

    def test_mismatch(self):
        self.project["expected"]["higher"]=0
        self.key=self.author.process(self.project,True)["sha256"]
        self.fields["decision"]="No change requested"
        report=self.review()
        self.assertEqual(report["outcome"],"mismatch")
        self.assertEqual(self.send("import",report=report)["counts"]["peer concern"],1)

    def test_no_concern(self):
        self.fields["decision"]="No change requested"
        self.assertFalse(self.send("import",report=self.review())["needsReview"])
