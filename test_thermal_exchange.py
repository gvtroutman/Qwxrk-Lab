import base64
import copy
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

import replication
import thermal_pilot as pilot
import thermal_exchange as exchange
from test_thermal_pilot import synthetic


class ExchangeTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder=Path(temp.name)
        self.request=replication.Registry(self.folder).request
        self.round=self.request(dict(op='thermal-create',teams=['North private','East private','West private']))
        self.rid=self.round['id']

    def contribution(self,index,sign=1):
        team=self.round['teams'][index]['team']
        kit=base64.b64decode(self.request(dict(op='thermal-kit',id=self.rid,team=team)))
        path=self.folder/str(index)
        with zipfile.ZipFile(io.BytesIO(kit)) as z:
            z.extractall(path)
        plan=pilot.request(path,dict(op='create',notes='Private setup details'))['plan']
        record=pilot.request(path,dict(op='submit',id=plan['id'],raw=synthetic(plan,sign),log='secret notes',measured=True))
        (path/'record.json').write_bytes(exchange.encode(record))
        subprocess.run([sys.executable,'thermal_exchange.py','return','record.json'],cwd=path,
                       input='yes\nyes\n',text=True,check=True,capture_output=True)
        return dict(json.loads((path/'contribution.json').read_bytes()),op='submit')

    def test_round(self):
        a=self.contribution(0)
        with self.assertRaises(ValueError):self.request(a,True)
        for key in ('protocol','analysisSHA256','orders'):
            bad=copy.deepcopy(a)
            bad['record']['plan'][key]='changed'
            with self.assertRaises(ValueError):self.request(bad)
        bad=copy.deepcopy(a)
        bad['record']['result']['meanPct']=999
        with self.assertRaises(ValueError):self.request(bad)
        self.request(a)
        with self.assertRaises(ValueError):self.request(a)
        self.assertNotIn('record',json.dumps(self.request(dict(op='view',id=self.rid))))
        b=self.contribution(1,-1)
        with self.assertRaises(ValueError):self.request(dict(b,record=a['record']))
        self.request(b)
        with self.assertRaises(ValueError):self.request(dict(op='release',id=self.rid))
        closed=self.request(dict(op='close',id=self.rid,received=[a['team'],b['team']]))
        self.assertNotIn('token',json.dumps(closed))
        archive=base64.b64decode(self.request(dict(op='release',id=self.rid)))
        root=self.folder/'export'
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            z.extractall(root)
            for filename in z.namelist():
                for secret in [a['token'],a['team'],'Private setup details','secret notes']:
                    self.assertNotIn(secret.encode(),z.read(filename))
        subprocess.run([sys.executable,'thermal_exchange.py','replay'],cwd=root,check=True)
        self.assertIn('Reversed direction',(root/'report.md').read_text())
        (root/'dataset.json').write_text('{}')
        with self.assertRaises(ValueError):exchange.replay(root)

    def test_private(self):
        a,b=self.contribution(0),self.contribution(1,-1)
        self.request(dict(a,consent=False))
        self.request(b)
        self.request(dict(op='close',id=self.rid,received=[a['team'],b['team']]))
        with self.assertRaises(ValueError):self.request(dict(op='release',id=self.rid))


if __name__=='__main__':unittest.main()
