import unittest
from unittest.mock import patch

import reference_solvers
import replicate
import theory_generalization as g
import theory_refinement
from test_theory_refinement import fixture


def agenda(name):
    a = fixture(name)
    a['policy']['budget'] = 200
    a['refinement'] = theory_refinement.build(a)
    return a


class GeneralizationTests(unittest.TestCase):
    def test_scope_and_counterexamples(self):
        for name,cost,count in [('thermal',60,12),('network',72,16)]:
            a = agenda(name)
            report = a['generalization'] = g.build(a)
            self.assertEqual(report['spent'],cost)
            e = report['experiments'][0]
            p,r = e['plan'],e['result']
            self.assertEqual(g.digest(p),e['id'])
            self.assertEqual(len(p['cases']),48)
            self.assertEqual({c['size'] for c in p['cases']},{8,16,24,36})
            self.assertEqual(len(r['rows']),48)
            self.assertEqual(sum(len(t['misses']) for t in r['groups'] if t['probe']),count)
            self.assertTrue(all(row['matched']!=c['probe'] for c,row in zip(p['cases'],r['rows'])))
            self.assertIn('Matched sampled extensions',g.page(report))
            g.validate(a)
            r['rows'][0]['observed'] += .1
            with self.assertRaises(ValueError):
                g.validate(a)
            p['cases'][0]['prediction'] += .1
            self.assertEqual(g.evaluate(p)['verdict'],'Extension contradicted')

    def test_reference_scores_at_parent_size(self):
        for c in g.cases('thermal',12):
            v,x = c['design'],c['setting']
            self.assertAlmostEqual(g.fin_score(v,x),reference_solvers.fin(v,x),places=11)
        for c in g.cases('network',12):
            if c['ratio']==1:
                view = [[i,(i+1)%12] for i in range(12)]+c['design']
                self.assertAlmostEqual(g.ring_score(12,c['design'],1,c['setting']),
                                       replicate.network(dict(view=view),outages=c['setting']),places=11)

    def test_budget_eligibility_and_lineage(self):
        a = agenda('thermal')
        r = a['refinement']['revisions'][0]
        a['policy']['budget'] = a['spent']+a['validation']['spent']+a['refinement']['spent']+59
        with patch.object(g,'evaluate',side_effect=AssertionError):
            self.assertIn('budget',g.build(a)['deferred'][0]['reason'])
            a['policy']['budget'] += 1
            with patch.dict(a['policy'],disabled=['thermal']):
                self.assertEqual(g.build(a)['spent'],0)
            with patch.dict(r['result'],verdict='Retain as unsuccessful revision'):
                self.assertFalse(g.build(a)['experiments'])
            r['plan']['cases'][0]['revised'] += .01
            with self.assertRaises(ValueError):
                g.build(a)
            r['id'] = g.digest(r['plan'])
            self.assertIn('parent',g.build(a)['deferred'][0]['reason'])
