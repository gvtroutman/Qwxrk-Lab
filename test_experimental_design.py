import csv
import io
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import experimental_design as d
import uncertainty as u


def fixture():
    a = dict(policy=dict(budget=544,disabled=[]),spent=0)
    for k in ('validation','refinement','generalization','expansion','adversarial','precision'):
        a[k] = dict(spent=0)
    a['precision']['modules'] = dict(thermal=dict(binary64=1,cases=[]))
    design = json.loads((Path(__file__).parent/'thermal_lab/design.json').read_bytes())
    a['uncertainty'] = u.build(a,design,{})
    return a


class DesignTests(TestCase):
    def setUp(self):
        self.a = fixture()

    def test_ranking_and_worksheet(self):
        r = self.a['experimentalDesign'] = d.build(self.a,1)
        best = r['selected']
        self.assertEqual(len(r['candidates']),54)
        self.assertEqual(r['spent'],54)
        self.assertEqual((best['condition'],best['pairs'],best['scale']),('R1 nominal',6,.5))
        self.assertLess(best['worst'],1)
        self.assertTrue(all(x['worst']>1 for x in r['candidates'] if x['scale']==1))
        self.assertEqual(sum(x['first']=='flat' for x in r['schedule']),3)
        sheet = d.worksheet(r)
        rows = list(csv.DictReader(io.StringIO(sheet)))
        self.assertEqual(len(rows),60)
        self.assertTrue(all(not row['power_W'] and not row['specimen'] for row in rows))
        d.validate(self.a,lambda path:sheet.encode())
        with self.assertRaises(ValueError):
            d.validate(self.a,lambda path:b'changed')
        best['pairs'] = 18
        with self.assertRaises(ValueError):
            d.validate(self.a,lambda path:sheet.encode())

    def test_predictor_against_explicit_enumeration(self):
        # At one pair, the independent and persistent meter scenarios coincide.
        c = self.a['uncertainty']['conditions'][0]
        prior = d.moments(c)
        _,mu,var = d.meter(u.DEFAULTS,1)
        fit = d.estimate(prior,prior,prior['between'],mu,var,1,True)
        errors = []
        for item in c['grid']:
            target = float(prior['mean']+prior['centered'][tuple(item['levels'][:2])])
            for factor,mass in u.measurement(u.DEFAULTS):
                reading = (100+item['gainPct'])*float(factor)-100
                predicted = fit['intercept']+fit['slope']*reading
                errors.append((target-predicted)**2*mass*item['weight'])
        self.assertAlmostEqual(math.sqrt(math.fsum(errors)/4**7),fit['rmse'],places=11)

    def test_persistence_and_transfer(self):
        r = d.build(self.a,1)
        rows = [x for x in r['candidates'] if x['scale']==1 and x['condition']=='R1 nominal']
        a,b = [next(x['scenarios'] for x in rows if x['pairs']==n) for n in (6,24)]
        self.assertGreater(a['sharedPersistent']['rmse'],a['sharedIndependent']['rmse'])
        self.assertGreater(a['sharedPersistent']['rmse'],b['sharedPersistent']['rmse'])
        self.assertGreater(b['sharedPersistent']['rmse'],1.)
        self.assertEqual(a['sharedPersistent'],a['separatePersistent'])
        altered = next(c for c in r['candidates'] if c['h']=='1/25')['scenarios']
        self.assertGreater(altered['separateIndependent']['rmse'],altered['sharedIndependent']['rmse'])

    def test_decision_gates(self):
        for goal in (1e-6,100):
            r = d.build(self.a,goal)
            self.assertIsNone(r['selected'])
            self.assertFalse(r['schedule'])
        self.a['policy']['budget'] = 134
        self.assertEqual(d.build(self.a,1)['spent'],0)
        self.a['policy']['budget'] += 1
        self.assertEqual(d.build(self.a,1)['spent'],54)
        self.a['policy']['disabled'] = ['thermal']
        self.assertFalse(d.build(self.a,1)['candidates'])
        self.a['policy']['disabled'] = []
        self.a['uncertainty']['status'] = 'Outstanding numerical findings'
        self.assertFalse(d.build(self.a,1)['candidates'])

    def test_settings(self):
        for goal in [True,0,-1,float('nan'),float('inf')]:
            with self.assertRaises(ValueError):
                d.target(goal)
        with TemporaryDirectory() as folder:
            path = Path(folder)/'experimental_design.json'
            path.write_text('{"targetRMSE":0.5}')
            self.assertEqual(d.settings(path.parent),.5)
            path.write_text('{"unknown":0.5}')
            with self.assertRaises(ValueError):
                d.settings(path.parent)
