from copy import deepcopy
from fractions import Fraction as Q
from unittest import TestCase
from unittest.mock import patch

import theorem_search as t


def example():
    m=dict(numerator=[[-.01,[1]]],denominator=[])
    p=dict(kind='equation',labels=['S','L'],search=dict(leaders=[dict(model=m,equation='-1/100 * L')]))
    key=t.lab.digest(p)
    return dict(jobs=[dict(id=key,name='network',plan=p)],equationProofs=dict(modules=dict(
        network=dict(status='checked',job=key,modelSHA256=t.lab.digest(m)))))


class Theorems(TestCase):
    def test_search_finds_an_unseen_boundary(self):
        model=dict(numerator=[[1,[0,1]],[-4,[0,1,1]]],denominator=[[1,[0]]])
        for order,signs in [(1,[1,0,-1]),(2,[-1,0,1])]:
            result=t.probe(model,0,order)
            self.assertEqual(result['cut'],'1/4')
            self.assertEqual([r['sign'] for r in result['branches']],signs)
            witness=result['counterexample']
            delta=t.difference(model,list(map(Q,witness['inputs'])),0,Q(witness['step']),order)
            self.assertEqual(str(delta),witness['difference'])
            self.assertNotEqual(t.sign(delta),result['initial'])

    def test_no_unsupported_refinement(self):
        result=t.probe(dict(numerator=[[1,[0]],[-1,[0,0]]],denominator=[]),0,1)
        self.assertFalse(result['branches'])
        self.assertIn('counterexample',result)

    def test_unverified_law_excluded(self):
        data=example()
        data['equationProofs']['modules']['network']['status']='unavailable'
        with patch.object(t.lean,'compile_claims',side_effect=AssertionError):
            report,files=t.build(data)
        self.assertFalse(files)
        self.assertFalse(report['results'])

    def test_unavailable_not_promoted(self):
        with patch.object(t.lean,'environment',return_value=None):
            report,_=t.build(example())
        self.assertEqual(len(report['results']),2)
        self.assertTrue(all(r['status']=='unavailable' for r in report['results'].values()))

    def test_isolated_failure(self):
        def check(code,names):
            if any('_2_' in k for k in names):
                return None,'proof failed'
            return {k:[] for k in names},''
        with patch.object(t.lean,'environment',return_value={'lean':'fixture'}),patch.object(t.lean,'compile_claims',side_effect=check):
            report,_=t.build(example())
        self.assertEqual([r['status'] for r in report['results'].values()],['checked','unproved'])

    def test_tamper(self):
        data=example()
        with patch.object(t.lean,'environment',return_value=None):
            data['theoremSearch'],files=t.build(data)
        read=lambda _:files['conjectures'].encode()
        t.validate(data,read)
        with self.assertRaises(ValueError):
            t.validate(data,lambda _:b'altered')
        changed=deepcopy(data)
        changed['theoremSearch']['modules']['network']['searches'][0]['initial']=1
        with self.assertRaises(ValueError):
            t.validate(changed,read)
        data['jobs'][0]['plan']['labels']=['untrusted','input']
        with self.assertRaises(ValueError):
            t.prepare(data)
