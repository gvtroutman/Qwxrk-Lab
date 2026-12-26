"""Model-level deductions, adverse cases and prediction isolation."""
from unittest import TestCase
from unittest.mock import patch
import copy
import math

import director
import theory_lab as t


class ExplanationTests(TestCase):
    def test_isolated_fins(self):
        for n in range(1,7):
            v=[1,0]*n+[0]*(12-2*n)
            for h in (.01,.1,1/6,.4,.9):
                exact=n*h*(1-6*h)/((12+n)*(1+3*h))
                self.assertAlmostEqual(t.thermal_bound(v,h),exact)
                self.assertAlmostEqual(t.lab.score('thermal',v,h)-h,exact)
        self.assertEqual(t.thermal_bound([0]*12,.2),0.)

    def test_bound_and_refutation(self):
        p=dict(name='thermal',control=[0]*12,parent=[2,1,0,2,1]+[0]*7)
        t.thermal(p)
        self.assertFalse(t.evaluate(p)['failures'])
        p['checks'][0]['prediction']+=.01
        self.assertEqual(t.evaluate(p)['failures'],[1])

    def test_length_model_and_scope(self):
        candidates=[[int(edge in ((0,2),(1,k))) for edge in t.lab.research.CHORDS] for k in (4,6)]
        trials=[dict(rows=[dict(margin=-.02*(.5+math.sin(math.pi*(k-1)/12)))]) for k in (4,6)]
        job=dict(plan=dict(candidates=candidates),result=dict(trials=trials))
        p=dict(name='network',parent=candidates[0],control=[0]*54)
        t.network(p,job)
        self.assertAlmostEqual(p['inferredCost'],.01)
        result=t.evaluate(p)
        self.assertFalse(result['failures'])
        self.assertEqual(len(result['outside']),5)
        self.assertLess(result['predictionMAE']['fitted'],result['predictionMAE']['countOnly'])

    def test_fitted_prediction_frozen_before_scoring(self):
        training=[dict(setting=i,margin=1+2*t.features([0]*18,i)[0]) for i in range(12)]
        p=dict(name='emergence',parent=[0]*18,control=[1]*18)
        with patch.object(t.lab.solver_bench,'methods',side_effect=AssertionError):
            t.emergence(p,training)
        self.assertEqual(p['selected'],0)
        self.assertAlmostEqual(p['models'][0]['slope'],2.)
        self.assertFalse(set(p['trainingSeeds']) & {c['setting'] for c in p['checks']})
        fixed=copy.deepcopy(p)
        with patch.object(t.lab.solver_bench,'methods',return_value=dict(primary=lambda:0.,independent=lambda:0.)):
            result=t.evaluate(p)
        self.assertEqual(p,fixed)
        self.assertEqual(len(result['rows']),24)
        training[0]['setting']=270001
        with self.assertRaises(ValueError):
            t.emergence(p,training)

    def test_gate(self):
        job=dict(name='thermal',plan=dict(kind='campaign'),state='Deferred')
        jobs=[]
        director.advance(jobs,job,dict(theories=True))
        job.update(state='Recorded',result=dict(error='Mismatch'))
        director.advance(jobs,job,dict(theories=True))
        job['result']=dict(decision='Round limit reached')
        director.advance(jobs,job,dict(theories=False))
        self.assertEqual(jobs,[])

    def test_solver_conflict(self):
        p=dict(name='thermal',control=[0]*12,parent=[1]*12)
        t.thermal(p)
        with patch.object(t.lab.solver_bench,'methods',return_value=dict(a=lambda:0.,b=lambda:1.)):
            with self.assertRaises(ArithmeticError):
                t.evaluate(p)
