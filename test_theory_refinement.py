import unittest
from unittest.mock import patch

import discovery_validation as dv
import theory_refinement as t


def fixture(name):
    if name=='thermal':
        model = dict(numerator=[[1/12,[0,1]],[-.5,[0,1,1]]],denominator=[[1/12,[0]],[3,[1]],[.25,[0,1]]])
    else:
        model = dict(numerator=[[-.01,[1]]],denominator=[])
    leader = dict(model=model,equation=name+' equation')
    job = dict(name=name,id='parent',plan=dict(search=dict(leaders=[leader]),checks=[]))
    agenda = dict(jobs=[job],spent=3,policy=dict(budget=100,disabled=[]),theoremSearch=dict(modules={}))
    plan = dv.prepare(agenda,name,[dict(job='parent',lemma='equation',id='eq',claim='equation')])
    exp = dict(plan=plan,result=dv.evaluate(plan))
    agenda['validation'] = dict(spent=plan['cost'],experiments=[exp])
    return agenda


class RefinementTests(unittest.TestCase):
    def test_both_revisions(self):
        for name,rule,count in [('thermal','runs',18),('network','union',12)]:
            a = fixture(name)
            a['refinement'] = t.build(a)
            rev = a['refinement']['revisions'][0]
            p,r = rev['plan'],rev['result']
            self.assertEqual(p['selected'],rule)
            self.assertEqual(len(r['rows']),count)
            self.assertEqual(len(p['candidates']),3)
            self.assertGreater(r['parentMAE'],.001)
            self.assertEqual(r['misses'],[])
            self.assertEqual(rev['id'],t.digest(p))
            self.assertIn('Supported in simulation',t.page(a['refinement']))
            t.validate(a)
            p['cases'][0]['revised'] += .01
            with self.assertRaises(ValueError):
                t.validate(a)
            self.assertIn('unsuccessful',t.evaluate(p)['verdict'])

    def test_selection_uses_failure_only(self):
        a = fixture('thermal')
        exp = a['validation']['experiments'][0]
        c = exp['plan']['cases'][-1]
        y = c['prediction']+t.heat('local',c['design'],c['setting'])
        exp['result']['rows'][-1].update(margin=y,error=abs(y-c['prediction']))
        rev = t.build(a)['revisions'][0]
        self.assertEqual(rev['plan']['selected'],'local')
        self.assertTrue(rev['result']['misses'])
        self.assertIn('unsuccessful',rev['result']['verdict'])

    def test_scope_and_budget(self):
        a = fixture('network')
        a['policy']['budget'] = 3+a['validation']['spent']+13
        with patch.object(t,'evaluate',side_effect=AssertionError):
            self.assertEqual(t.build(a)['spent'],0)
            a['policy']['budget'] += 1
            a['policy']['disabled'] = ['network']
            self.assertFalse(t.build(a)['revisions'])
            a['policy']['disabled'] = []
            a['validation']['experiments'][0]['result']['rows'][-1]['error'] = 0.
            self.assertFalse(t.build(a)['revisions'])

    def test_unused_cases_and_lineage(self):
        a = fixture('thermal')
        v,x,_ = next(t.designs('thermal'))
        a['jobs'][0]['plan']['checks'].append(dict(design=v,setting=x))
        a['refinement'] = t.build(a)
        plan = a['refinement']['revisions'][0]['plan']
        self.assertEqual(len(plan['cases']),17)
        self.assertNotIn((v,x),[(c['design'],c['setting']) for c in plan['cases']])
        a['validation']['experiments'][0]['result']['rows'][-1]['margin'] += .002
        with self.assertRaises(ValueError):
            t.validate(a)
