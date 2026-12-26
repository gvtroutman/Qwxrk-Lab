import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

import thermal_pilot as pilot


def synthetic(plan,sign=1):
    rows=list(csv.reader(io.StringIO(pilot.template(plan))))
    for r in rows[1:]:
        ratio=1 if r[1]=='flat' else 1.5*(1+sign*(.10+int(r[0])*.01))
        r[3:]=['32','22',str(.1+ratio),'.1']
    return '\n'.join(','.join(r) for r in rows)


class PilotTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.plan=pilot.request(self.root,dict(op='create',notes='Synthetic test only, no real readings.'))['plan']

    def test_effect_and_reversal(self):
        self.assertEqual(sum(o[0]=='flat' for o in self.plan['orders']),3)
        for sign in (1,-1):
            result=pilot.analyze(self.plan,synthetic(self.plan,sign))
            self.assertAlmostEqual(result['meanPct'],13.5*sign)
            self.assertEqual(result['verdict'],'Positive direction' if sign>0 else 'Reversed direction')
            self.assertEqual(len(result['pairs']),6)
        self.assertAlmostEqual(self.plan['predictedPct'],13.97849462,places=6)

    def test_closed(self):
        data=dict(op='submit',raw=synthetic(self.plan,-1),id=self.plan['id'],log='test')
        with self.assertRaises(ValueError):pilot.request(self.root,data)
        data['measured']=True
        record=pilot.request(self.root,data)
        self.assertEqual(pilot.request(self.root,dict(op='list')),[record])
        with self.assertRaises(ValueError):pilot.request(self.root,data)
        json.dumps(record,allow_nan=False)

    def test_quality(self):
        raw=synthetic(self.plan)
        self.assertEqual(pilot.analyze(self.plan,raw.replace(',32,',',36,',1))['verdict'],'Protocol deviation')
        for invalid in (raw.replace(',32,',',NaN,',1),raw.replace(',flat,',',finned,',1),raw.splitlines()[0]):
            with self.assertRaises(ValueError):pilot.analyze(self.plan,invalid)


if __name__=='__main__':unittest.main()
