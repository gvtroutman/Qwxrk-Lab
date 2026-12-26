"""Isolated prospective accuracy rounds with synthetic pilot data."""
import base64
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from replication import Registry
from test_thermal_pilot import synthetic
import thermal_pilot as pilot


class AccuracyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.call = Registry(self.root).request
        self.body = dict(op='accuracy-create', groups=[['A','B'],['C','D']], tolerance=4,
                         rationale='Synthetic regression fixture only.')

    def view(self):
        return self.call(dict(op='accuracy-view',id=self.key))

    def begin(self):
        self.key = self.call(self.body)
        self.rounds = self.view()['plan']['rounds']

    def finish(self, i, reverse=False, missing=False, drift=False):
        rid = self.rounds[i]['id']
        r = self.call(dict(op='view',id=rid))
        for j,t in enumerate(r['teams'][:2] if missing else r['teams']):
            plan = pilot.request(self.root,dict(op='create',notes='Temporary fixture only'))['plan']
            raw = synthetic(plan,-1 if reverse else 1).replace('32,22,',f'{32+i*2+j},{22+i*2+j},')
            if drift:
                raw = raw.replace('32,22,','34,24,',1)
            record = pilot.request(self.root,dict(op='submit',id=plan['id'],raw=raw,log='test',measured=True))
            self.call(dict(op='submit',id=rid,plan=r['plan'],format='thermal-return/1',record=record,
                           independent=True,consent=False,**t))
        self.call(dict(op='close',id=rid,received=self.rounds[i]['teams'][:2] if missing else self.rounds[i]['teams']))

    def test_blind_and_replay(self):
        self.begin()
        self.finish(0)
        self.assertNotIn('result',self.view())
        self.assertNotIn('token',json.dumps(self.view()))
        with self.assertRaises(ValueError):
            self.call(dict(op='accuracy-export',id=self.key))
        self.finish(1)
        self.assertEqual(self.view()['result']['verdict'],'All teams within tolerance')
        data = base64.b64decode(self.call(dict(op='accuracy-export',id=self.key)))
        folder = self.root/'replay'
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            z.extractall(folder)
        self.assertNotIn('token',(folder/'private.json').read_text())
        subprocess.run([sys.executable,'thermal_accuracy.py'],cwd=folder,check=True)
        (folder/'private.json').write_text('{}')
        with self.assertRaises(ValueError):
            import thermal_accuracy
            thermal_accuracy.replay(folder)

    def test_invalid(self):
        for change in [dict(groups=[['A','B']]),dict(groups=[['A','B'],['a','C']]),
                       dict(tolerance=True),dict(tolerance=float('nan')),dict(tolerance=0),dict(rationale='')]:
            with self.assertRaises(ValueError):
                self.call(dict(self.body,**change))
        for op in ['accuracy-create','accuracy-view','accuracy-export','accuracy-list']:
            with self.assertRaises(ValueError):
                self.call(dict(self.body,op=op),public=True)
        self.assertFalse(self.call(dict(op='list')))

    def test_missed(self):
        self.begin()
        self.finish(0)
        self.finish(1,reverse=True)
        self.assertEqual(self.view()['result']['verdict'],'Outside tolerance')

    def test_incomplete(self):
        self.body['groups'][1].append('E')
        self.body['tolerance']=1
        self.begin()
        self.finish(0,drift=True)
        self.finish(1,missing=True)
        result=self.view()['result']
        self.assertEqual(result['verdict'],'Inconclusive')
        self.assertEqual([r['outcome'] for r in result['rows']],
                         ['Quality review','Inconclusive','Inconclusive','Inconclusive','Missing'])
