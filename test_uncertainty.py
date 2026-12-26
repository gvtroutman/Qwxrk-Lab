import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import uncertainty as u


class UncertaintyTests(TestCase):
    def setUp(self):
        self.raw = (Path(__file__).parent/'thermal_lab/design.json').read_bytes()
        self.design = json.loads(self.raw)
        self.a = dict(policy=dict(budget=100,disabled=[]),spent=19)
        for key in ('validation','refinement','generalization','expansion','adversarial','precision'):
            self.a[key] = dict(spent=0)
        self.a['precision']['modules'] = dict(thermal=dict(binary64=1,cases=[]))
        self.zero = {k:0 for k in u.DEFAULTS}

    def test_nominal_and_threshold(self):
        report = u.build(self.a,self.design,self.zero)
        self.assertEqual(report['spent'],81)
        nominal,half,cross = report['conditions']
        self.assertAlmostEqual(nominal['nominal'],13.978494623655914)
        self.assertAlmostEqual(half['nominal'],22.61904761904762)
        for c in report['conditions']:
            self.assertEqual(c['observable']['interval'],[c['nominal']]*2)
            self.assertEqual(sum(c['shares'].values()),0)
            self.assertEqual(c['decisionChange'],0)
        self.assertEqual(cross['observable']['tie'],1)

    def test_independent_measurement(self):
        cfg = dict(self.zero,netPowerPct=1)
        c = u.scenario('test',u.Q(1,6),cfg)
        self.assertEqual(c['model']['interval'],[0,0])
        self.assertEqual(c['observable']['positive'],5/16)
        self.assertEqual(c['observable']['tie'],6/16)
        self.assertEqual(c['decisionChange'],5/16)
        self.assertAlmostEqual(c['shares']['Measurement'],1)
        self.assertAlmostEqual(c['observable']['maximum'],200/99)

    def test_distribution_and_audit(self):
        r = self.a['uncertainty'] = u.build(self.a,self.design,{})
        u.validate(self.a,lambda path:self.raw)
        for c in r['conditions']:
            self.assertEqual(c['combinations'],2187)
            self.assertAlmostEqual(sum(c['shares'].values()),1)
            self.assertEqual(sum(x['weight'] for x in c['grid']),64)
        self.assertIn('No measured input distributions',u.page(r))
        self.assertLess(r['conditions'][-1]['observable']['minimum'],0)
        r['conditions'][0]['observable']['interval'][0] += .1
        with self.assertRaises(ValueError):
            u.validate(self.a,lambda path:self.raw)

    def test_config_and_geometry_guards(self):
        for cfg in [dict(riseC=10),dict(netPowerPct=-1),dict(heightMm=4),dict(materialPct=True),
                    dict(environmentPct=float('nan')),dict(other=1)]:
            with self.assertRaises(ValueError):
                u.parameters(cfg)
        with TemporaryDirectory() as folder:
            path = Path(folder)/'uncertainty.json'
            path.write_text('{"heightMm":0.05}')
            self.assertEqual(u.settings(Path(folder))['heightMm'],.05)
        self.design['parts']['finned']['heights'] = [1]*6+[0]*6
        with self.assertRaises(ValueError):
            u.build(self.a,self.design,{})

    def test_budget_and_prerequisites(self):
        self.a['spent'] += 1
        self.assertEqual(u.build(self.a,self.design,{})['spent'],0)
        self.a['spent'] = 0
        self.a['policy']['disabled'] = ['thermal']
        self.assertFalse(u.build(self.a,self.design,{})['conditions'])
        self.a['policy']['disabled'] = []
        self.a['precision']['modules']['thermal']['cases'].append(dict(status='unresolved'))
        self.assertFalse(u.build(self.a,self.design,{})['conditions'])
