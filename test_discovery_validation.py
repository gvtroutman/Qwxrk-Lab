import unittest
from unittest.mock import patch

import discovery_validation as d
import reference_solvers
import replicate


class ValidationTests(unittest.TestCase):
    def setUp(self):
        model = dict(numerator=[[1,[0,1]],[-6,[0,1,1]]],denominator=[[11,[]],[1,[0]],[36,[1]],[3,[0,1]]])
        plan = dict(kind='equation',search=dict(leaders=[dict(model=model)]),checks=[])
        job = dict(name='thermal',id='job',plan=plan)
        claim = dict(module='thermal',proof='checked',verdict='Matches within tolerance',classification='Unresolved',
                     job='job',id='curve',lemma='curve',claim='Negative second difference')
        branch = dict(claim='curve',sign=-1,region='all')
        search = dict(axis=1,order=2,branches=[branch])
        self.a = dict(jobs=[job],spent=7,policy=dict(budget=20,disabled=[]),novelty=dict(items=[claim]),
                      theoremSearch=dict(modules=dict(thermal=dict(searches=[search]))))

    def test_new_solvers_against_existing_implementations(self):
        for name in d.RIVALS:
            for v,x,_ in d.designs(name):
                if name=='thermal':
                    self.assertAlmostEqual(d.thermal(v,x),reference_solvers.fin(v,x),places=11)
                else:
                    self.assertAlmostEqual(d.network(v,x),replicate.network(reference_solvers.decode(name,v),x),places=11)

    def test_curvature_and_scope(self):
        report = self.a['validation'] = d.build(self.a)
        self.assertEqual(report['spent'],13)
        result = report['experiments'][0]['result']
        self.assertEqual(result['probeFailures'],1)
        self.assertTrue(result['physicalCandidate'])
        self.assertEqual(len(result['outcomes'][0]['differences']),3)
        d.validate(self.a)
        result['rows'][0]['margin'] += .001
        with self.assertRaises(ValueError):
            d.validate(self.a)

    def test_gates(self):
        self.a['spent'] += 1
        self.assertEqual(d.build(self.a)['spent'],0)
        self.a['spent'] = 0
        self.a['policy']['disabled'] = ['thermal']
        self.assertEqual(d.build(self.a)['spent'],0)
        self.a['policy']['disabled'] = []
        claim = self.a['novelty']['items'][0]
        for key,value in [('proof','unproved'),('classification','Previously established'),('verdict','No predictive improvement')]:
            with patch.dict(claim,{key:value}):
                self.assertEqual(d.build(self.a)['spent'],0)
        v,x,_ = next(d.designs('thermal'))
        self.a['jobs'][0]['plan']['checks'].append(dict(design=v,setting=x))
        self.assertIn('overlap',d.build(self.a)['deferred'][0]['reason'])

    def test_wrong_sign_and_indistinguishable_rival(self):
        plan = d.build(self.a)['experiments'][0]['plan']
        plan['tests']['curve']['sign'] = 1
        self.assertFalse(d.evaluate(plan)['physicalCandidate'])
        plan['tests']['curve']['sign'] = -1
        for c in plan['cases']:
            c['rival'] = c['prediction']
        self.assertFalse(d.evaluate(plan)['physicalCandidate'])
        plan['cases'][0]['prediction'] += .01
        self.assertFalse(d.evaluate(plan)['matched'])
