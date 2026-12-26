import io
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

import manuscript as m
import scientific_review as s
import test_scientific_review as base


class Manuscripts(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.path=self.root/'reports/package.zip'
        self.path.parent.mkdir()
        self.update('first')
        self.rid=None
        self.rid=self.call('create',package=s.digest(self.path.read_bytes()),count=2,finding='QWX-TEST')

    def call(self,op,**kw):
        return s.request(self.root,dict(op=op,id=self.rid,**kw))

    def update(self,key):
        with ZipFile(io.BytesIO(base.fixture(key))) as z:
            data={k:json.loads(z.read(k)) for k in z.namelist() if k!='SHA256.json'}
        data['summary.json']['studies']['test'].update(ids=['A'],target='Example',checks=[
            dict(method='Example check',error=.1,tolerance=.2,agrees=True)])
        data['audit.json']['modules']=dict(test=dict(flagged=[],warnings=[],errors=[]))
        files={k:s.encode(v).encode() for k,v in data.items()}
        files['SHA256.json']=s.encode({k:s.digest(v) for k,v in files.items()}).encode()
        import base64
        self.path.write_bytes(base64.b64decode(s.bundle(files)))

    def test_pinned_and_private(self):
        self.update('second')
        for i in (1,2):
            with ZipFile(io.BytesIO(__import__('base64').b64decode(self.call('kit',slot=i)))) as z:
                invite=json.loads(z.read('review.html').decode().split('const invitation=')[1].splitlines()[0])
            assessment=dict(invite,format='qwxrk-assessment/1',independent=True,reviewer='Secret name '+str(i),
                            methods='Test',expertise='Test',conflicts='Test',relationship='Test',assessment='Test',
                            references='Test',limitations='Test',permission='Private only' if i==1 else 'May quote anonymously',
                            decision='Major revision',objections=[dict(severity='Major',evidence='Objection '+str(i),change='Retest')])
            self.call('import',slot=i,data=assessment)
        pages,rows,record=m.build(self.root,self.rid)
        self.assertEqual(record['snapshot'],'first')
        self.assertNotIn('Objection',str(pages))
        self.call('close',received=[1,2],reason='Complete')
        text=str(m.build(self.root,self.rid))
        self.assertNotIn('Secret name',text)
        self.assertNotIn('Objection 1',text)
        self.assertIn('Objection 2',text)

    def test_reject_altered_metrics(self):
        stats=dict(wins=1,losses=0,ties=1,p=1,advantage=.25)
        self.assertEqual(m.verify_pairs([[2,1],[1,2]],[1,0],stats),[1,0])
        for field in stats:
            with self.assertRaises(ValueError):
                m.verify_pairs([[2,1],[1,2]],[1,0],dict(stats,**{field:42}))
