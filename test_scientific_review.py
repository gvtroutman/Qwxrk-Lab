import base64
import io
import json
from pathlib import Path
import re
import tempfile
import unittest
from zipfile import ZipFile

import scientific_review as s


def fixture(snapshot):
    study=dict(review=dict(id='QWX-TEST'),note='Test limitations',hypothesis=dict(question='Is it reproducible?'))
    files={'summary.json':s.encode(dict(snapshot=snapshot,studies=dict(test=study))).encode(),
           'audit.json':s.encode(dict(snapshot=snapshot)).encode(),
           'director.json':s.encode(dict(snapshot=snapshot,jobs=[])).encode()}
    files['SHA256.json']=s.encode({n:s.digest(b) for n,b in files.items()}).encode()
    return base64.b64decode(s.bundle(files))


class ScientificReview(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder=Path(temp.name)
        self.path=self.folder/'reports/package.zip'
        self.path.parent.mkdir()
        self.raw=fixture('initial')
        self.path.write_bytes(self.raw)
        self.rid=None
        self.create=dict(count=2,package=s.digest(self.raw),finding='QWX-TEST')
        self.rid=self.call('create',**self.create)

    def call(self,op,**kw):
        return s.request(self.folder,dict(op=op,id=self.rid,**kw))

    def packet(self,n):
        with ZipFile(io.BytesIO(base64.b64decode(self.call('kit',slot=n)))) as z:
            self.assertEqual(z.read('evidence.zip'),self.raw)
            page=z.read('review.html').decode('utf8')
            invite=json.loads(re.search(r'const invitation=(.+)',page)[1])
        return dict(invite,format='qwxrk-assessment/1',reviewer='Reviewer '+str(n),expertise='Thermal physics',
                    conflicts='Disclosed',relationship='None',independent=True,permission='Private only',
                    methods='Recalculated',assessment='Negative outcome',limitations='Sample size',references='None',
                    decision='Major revision',objections=[dict(severity='Major',evidence='Raw data',change='Retest')])

    def test_pin_seal_close_and_dissent(self):
        self.path.write_bytes(fixture('replacement'))
        with self.assertRaises(ValueError):
            self.call('create',**self.create)
        a,b=self.packet(1),self.packet(2)
        self.call('import',slot=1,data=a)
        view=s.encode(self.call('view'))
        self.assertNotIn('Negative outcome',view)
        self.assertNotIn(a['token'],view)
        for op in ('kit','archive'):
            with self.assertRaises(ValueError):
                self.call(op,slot=1)
        with self.assertRaises(ValueError):
            self.call('import',slot=2,data=dict(b,reviewer=a['reviewer'].upper()))
        self.call('import',slot=2,data=dict(b,decision='Support within scope',objections=[]))
        with self.assertRaises(ValueError):
            self.call('close',received=[1],reason='Stale request')
        self.call('close',received=[1,2],reason='Complete')
        self.call('note',slot=1,item=1,kind='Author response',author='Lab',note='Will retest')
        with ZipFile(io.BytesIO(base64.b64decode(self.call('archive')))) as z:
            self.assertEqual(z.read('evidence.zip'),self.raw)
            raw=z.read('round.json')
            self.assertNotIn(a['token'].encode(),raw)
            d=json.loads(raw)
            self.assertEqual(d['slots'][0]['assessment']['decision'],'Major revision')
            self.assertEqual(d['slots'][1]['assessment']['decision'],'Support within scope')
            self.assertEqual(d['notes'][0]['note'],'Will retest')
            self.assertEqual(d['meta']['snapshot'],'initial')

    def test_invalid_and_reused(self):
        a=self.packet(1)
        for patch in [dict(token='wrong'),dict(package='wrong'),dict(snapshot='wrong'),dict(slot=2),
                      dict(finding='other'),dict(manifest='wrong'),dict(round='wrong'),dict(independent='yes'),
                      dict(conflicts=''),dict(objections=[]),dict(receipt={})]:
            with self.subTest(patch=patch),self.assertRaises(ValueError):
                self.call('import',slot=1,data=dict(a,**patch))
        receipt=dict(format='qwxrk-replay/1',manifest=a['manifest'],fileErrors=['inputs.json'],passed=False)
        self.call('import',slot=1,data=dict(a,receipt=receipt))
        with self.assertRaises(ValueError):
            self.call('import',slot=1,data=a)
        self.call('close',received=[1],reason='One reviewer unavailable')
        self.assertFalse(self.call('view')['slots'][0]['assessment']['receipt']['passed'])
        with self.assertRaises(ValueError):
            self.call('kit',slot=2)

    def test_corrupt_package(self):
        self.path.write_bytes(b'invalid')
        self.assertEqual(self.packet(1)['snapshot'],'initial')
        with self.assertRaises(s.BadZipFile):
            self.call('catalog')
