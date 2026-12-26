from copy import deepcopy
import json
from unittest import TestCase
from unittest.mock import patch

import adversarial as a
import execution_checks as v


def fixture():
    data = dict(policy=dict(budget=544,disabled=[]),spent=0,
                executionChecks=dict(modules={k:dict(status='checked',tolerance=1e-9) for k in v.RULES}))
    for k in ('validation','refinement','generalization','expansion'):
        data[k] = dict(spent=0)
    return data


class StressTests(TestCase):
    def test_chord_order_and_orientation(self):
        for edges in ([[0,3]],[[3,0]],[[5,2],[0,3]],[[3,0],[2,5]]):
            c = dict(size=6,design=edges,setting=4,ratio=1.)
            t = v.capture('network',c)
            lo,hi,_ = v.network(c,t['events'])
            self.assertAlmostEqual(t['score'],float(lo),places=14)
            self.assertAlmostEqual(t['score'],float(hi),places=14)
        self.assertAlmostEqual(v.solver.network(6,[[3,0]],1.,4,'components'),1/15-.02)

    def test_weak_conductance(self):
        for heights,h in [([1,0,1],1e-18),([2,1,2],1e-17),([4,0,2,3],1e-12)]:
            c = dict(size=len(heights),design=heights,setting=h)
            trace = v.capture('thermal',c)
            y,_,_ = v.thermal(c,trace['events'])
            self.assertGreater(trace['score'],0)
            self.assertAlmostEqual(trace['score']/float(y),1,places=12)

    def test_sign_and_precision_diagnostics(self):
        c = dict(size=3,design=[1,0,1],setting=1e-18)
        t = v.capture('thermal',c)
        t['score'] = -1e-18
        self.assertEqual(a.measure('thermal',c,t,1e-9)['status'],'sign reversed')
        t['score'] = 0.
        self.assertEqual(a.measure('thermal',c,t,1e-9)['status'],'sign unresolved')
        c.update(design=[3,4,2],setting=1e10)
        r = a.measure('thermal',c,v.capture('thermal',c),1e-9)
        self.assertGreater(r['floatFloor'],1e-9)
        self.assertEqual(r['status'],'score exceeds tolerance')

    def test_adaptive_search_and_archive(self):
        data = fixture()
        report,files = a.build(data)
        data['adversarial'] = report
        self.assertEqual(report['spent'],len(files))
        self.assertLessEqual(report['spent'],sum(a.budget(k) for k in v.RULES))
        for name,m in report['modules'].items():
            self.assertTrue(any(t['plan']['stage']=='refine' for t in m['trials']))
            for i,t in enumerate(m['trials']):
                self.assertTrue(all(j<i for j in t['plan']['parents']))
                self.assertEqual(t['id'],a.digest(t['plan']))
        self.assertTrue(report['modules']['thermal']['findings'])
        self.assertFalse(report['modules']['network']['findings'])
        a.validate(data,files.__getitem__)
        files[next(iter(files))] += b' '
        with self.assertRaises(ValueError):
            a.validate(data,files.__getitem__)

    def test_disabled_and_budget(self):
        data = fixture()
        data['policy'].update(disabled=['thermal'],budget=a.budget('network')-1)
        with patch.object(v,'capture',side_effect=AssertionError):
            report,files = a.build(data)
        self.assertFalse(files)
        self.assertEqual(len(report['deferred']),2)
        data['executionChecks']['modules']['network']['status']='discrepancy'
        data['policy']['budget'] = 544
        self.assertEqual(a.build(data)[0]['spent'],0)
