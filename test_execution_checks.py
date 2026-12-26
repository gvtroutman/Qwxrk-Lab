from copy import deepcopy
import json
from unittest import TestCase
from unittest.mock import patch

import execution_checks as e


def sample(name):
    cases = list(e.solver.designs(name))
    c = cases[6] if name=='thermal' else cases[2]
    c['prediction'] = e.solver.predict(c,e.RULES[name])
    return c


def fixture():
    c = sample('thermal')
    p = dict(cases=[c],module='thermal',selected='layers',tolerance=1e-9)
    r = dict(verdict='Supported on sampled simulations',rows=[dict(observed=c['prediction'])])
    proof = dict(status='checked',claims={'grounded_inverse':{}})
    return dict(expansion=dict(experiments=[dict(id=e.digest(p),plan=p,result=r)]),
                proofCompletion=dict(modules=dict(thermal=proof)))


class ExecutionChecks(TestCase):
    def test_multilayer_and_temperature_faults(self):
        c = sample('thermal')
        t = e.capture('thermal',c)
        d = e.check('thermal',c,t,c['prediction'],1e-9)
        self.assertEqual(d['layers'],5)
        self.assertEqual(d['pivots'],sum(c['design']))
        for mutate in (lambda a:a[0]['matrix'][0].__setitem__(0,5.),
                       lambda a:a[-1]['bottom'].__setitem__(0,5.),
                       lambda a:a[1]['columns'].pop()):
            changed = deepcopy(t)
            mutate(changed['events'])
            with self.assertRaises(ValueError):
                e.check('thermal',c,changed,c['prediction'],1e-9)
        with self.assertRaises(ValueError):
            e.inverse([[e.Q(1),e.Q(1)],[e.Q(1),e.Q(1)]])

    def test_outages_and_cache_faults(self):
        c = sample('network')
        t = e.capture('network',c)
        d = e.check('network',c,t,c['prediction'],1e-9)
        self.assertEqual(d['outages'],210)
        self.assertGreater(d['merges'],0)
        for mutate in (lambda events:events.pop(0),
                       lambda events:events[0][1].__setitem__(0,9),
                       lambda events:events[0][2].__setitem__(0,100),
                       lambda events:next(row[3] for row in events if row[3])[0].__setitem__(3,100),
                       lambda events:events[-1].update(cost=0.),
                       lambda events:events[-1].update(restored=0)):
            changed = deepcopy(t)
            mutate(changed['events'])
            with self.assertRaises(ValueError):
                e.check('network',c,changed,c['prediction'],1e-9)

    def test_length_enclosures(self):
        for n,u,v,ratio,exact in [(8,0,4,1,2),(12,3,9,e.Q(3,4),e.Q(3,2)),(6,0,1,1,1)]:
            lo,hi = e.length(n,u,v,ratio)
            self.assertLessEqual(lo,exact)
            self.assertGreaterEqual(hi,exact)
            self.assertLess(hi-lo,e.Q(1,10**19))

    def test_archive_and_gate(self):
        a = fixture()
        a['executionChecks'],files = e.build(a)
        e.validate(a,files.__getitem__)
        self.assertIn('1 of 1 cases checked',e.page(a['executionChecks']))
        path = next(iter(files))
        files[path] += b' '
        with self.assertRaises(ValueError):
            e.validate(a,files.__getitem__)
        a['proofCompletion']['modules']['thermal']['status'] = 'unavailable'
        with patch.object(e,'capture',side_effect=AssertionError):
            self.assertFalse(e.build(a)[1])

    def test_execution_discrepancy_is_retained_and_fails_audit(self):
        a = fixture()
        t = e.capture('thermal',sample('thermal'))
        t['score'] += .01
        with patch.object(e,'capture',return_value=t):
            a['executionChecks'],files = e.build(a)
        self.assertEqual(a['executionChecks']['modules']['thermal']['status'],'discrepancy')
        self.assertIn('locked prediction',e.page(a['executionChecks']))
        with self.assertRaises(ValueError):
            e.validate(a,files.__getitem__)
