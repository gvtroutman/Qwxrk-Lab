"""Numerical discovery, locking, scope and negative results."""
import copy
from unittest import TestCase
from unittest.mock import patch

import director
import equation_search as eq


class EquationTests(TestCase):
    def test_recover_rational_function(self):
        samples=[dict(x=[x],y=(2*x-3*x*x)/(1+4*x),fold=i%4)
                 for i,x in enumerate([i/13 for i in range(1,17)])]
        fit=eq.search(samples,['x'])
        winner=fit['leaders'][0]
        self.assertLess(winner['validationMAE'],1e-10)
        self.assertAlmostEqual(eq.predict(winner['model'],[2.]),-8/9)
        self.assertEqual(winner['equation'],'(2 * x - 3 * x^2) / (1 + 4 * x)')

    def test_fraction_display(self):
        model=dict(numerator=[[1/12,[0,1]],[-.5,[0,1,1]]],denominator=[[1/12,[0]],[3,[1]],[.25,[0,1]]])
        self.assertEqual(eq.equation(model,['n','h']),'(n * h - 6 * n * h^2) / (12 + n + 36 * h + 3 * n * h)')
        self.assertAlmostEqual(eq.predict(model,[4,1/6]),0.)

    def test_guardrails(self):
        with self.assertRaises(ValueError):
            eq.predict(dict(numerator=[[1,[]]],denominator=[[-1,[0]]]),[1.])
        with self.assertRaises(ValueError):
            eq.search([dict(x=[1],y=2,fold=0)],['x'])
        samples=[dict(x=[i],y=0.,fold=i%2) for i in range(6)]
        self.assertEqual(eq.search(samples,['x'])['leaders'][0]['equation'],'0')
        samples[0]['y']=float('nan')
        with self.assertRaises(ValueError):
            eq.search(samples,['x'])

    def parent(self):
        plan=dict(name='network',kind='theory',control=[0]*54,checks=[])
        rows=[]
        for distance in range(2,7):
            v=[int(edge==(0,distance)) for edge in eq.lab.research.CHORDS]
            plan['checks'].append(dict(setting=1,design=v))
            rows.append(dict(margin=-.01*eq.inputs('network',v,1)[1]))
        return dict(id='parent',plan=plan,state='Recorded',result=dict(rows=rows))

    def test_plan_precedes_solver_and_excludes_probes(self):
        jobs=[]
        with patch.object(eq.lab.solver_bench,'methods',side_effect=AssertionError):
            director.advance(jobs,self.parent(),dict(theories=True,equations=True))
        plan=jobs[0]['plan']
        self.assertEqual(jobs[0]['cost'],17)
        self.assertEqual(plan['search']['leaders'][0]['equation'],'-1/100 * L')
        original=copy.deepcopy(plan)
        result=eq.evaluate(plan)
        self.assertEqual(plan,original)
        self.assertEqual(result['verdict'],'Matches within tolerance')
        self.assertEqual(result['testCount'],12)
        self.assertEqual(result['probeMisses'],3)
        plan['checks'][0]['prediction']=None
        self.assertEqual(eq.evaluate(plan)['verdict'],'Undefined prediction')

    def test_gates(self):
        parent=self.parent()
        jobs=[]
        director.advance(jobs,parent,dict(theories=True,equations=False))
        parent['state']='Deferred'
        director.advance(jobs,parent,dict(theories=True,equations=True))
        parent.update(state='Recorded',result=dict(error='Disagreement'))
        director.advance(jobs,parent,dict(theories=True,equations=True))
        self.assertFalse(jobs)

    def test_failed_prediction_retained(self):
        jobs=[]
        eq.append_job(jobs,self.parent())
        plan=jobs[0]['plan']
        for case in plan['checks']:
            case['prediction']=42.
        self.assertEqual(eq.evaluate(plan)['verdict'],'No predictive improvement')
        with patch.object(eq.lab.solver_bench,'methods',return_value=dict(a=lambda:0.,b=lambda:1.)):
            with self.assertRaises(ArithmeticError):
                eq.evaluate(plan)
