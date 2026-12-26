"""Equation source generation, proof gates and adversarial replay."""
from copy import deepcopy
from unittest import TestCase,skipUnless
from unittest.mock import patch

import equation_proofs as e


def agenda(name='network'):
    model=dict(numerator=[[-.01,[1]]],denominator=[])
    leader=dict(model=model,equation='-1/100 * L')
    p=dict(name=name,kind='equation',labels=['S','L'],search=dict(leaders=[leader]))
    return dict(jobs=[dict(plan=p,id=e.lab.digest(p),name=name,state='Recorded',
                           result=dict(verdict='Matches within tolerance'))])


class EquationProofTests(TestCase):
    def test_typed_terms_only(self):
        for bad in ['by sorry',True,.123456789,float('inf')]:
            with self.assertRaises(ValueError):
                e.generate('network',dict(numerator=[[bad,[1]]],denominator=[]))
        for bad in [-1,2,'0; axiom bad : False',True]:
            with self.assertRaises(ValueError):
                e.generate('network',dict(numerator=[[1,[bad]]],denominator=[]))

    def test_environment_absent(self):
        with patch.object(e.lean,'environment',return_value=None):
            result,files=e.build(agenda())
        self.assertEqual(result['modules']['network']['status'],'unavailable')
        self.assertIn('chord_score',files['network'])

    def test_gating(self):
        a=agenda('emergence')
        self.assertEqual(e.prepare(a)[0]['emergence']['status'],'empirical only')
        a=agenda()
        a['jobs'][0]['result']['verdict']='Lower prediction error'
        self.assertEqual(e.prepare(a)[0]['network']['status'],'numerical mismatch')
        a['jobs'][0]['state']='Deferred'
        self.assertFalse(e.prepare(a)[1])

    def test_evidence_tampering(self):
        a=agenda()
        with patch.object(e.lean,'environment',return_value={'lean':'fixture'}),patch.object(
                e.lean,'compile_claims',side_effect=lambda code,names:({n:[] for n in names},'')):
            a['equationProofs'],files=e.build(a)
        source=files['network'].encode()
        e.validate(a,lambda path:source)
        with self.assertRaises(ValueError):
            e.validate(a,lambda path:source+b'--edited')
        fake=deepcopy(a)
        fake['equationProofs']['modules']['network']['axioms']['ring_path']=['sorryAx']
        with self.assertRaises(ValueError):
            e.validate(fake,lambda path:source)
        a['jobs'][0]['plan']['search']['leaders'][0]['model']['numerator'][0][0]=-.02
        with self.assertRaises(ValueError):
            e.validate(a,lambda path:source)

    def test_changed_display(self):
        a=agenda()
        j=a['jobs'][0]
        j['plan']['search']['leaders'][0]['equation']='bogus'
        j['id']=e.lab.digest(j['plan'])
        with self.assertRaises(ValueError):
            e.prepare(a)

    @skipUnless(e.lean.LEAN and (e.lean.MATH/'.lake/build/lib/lean/Mathlib/Tactic/Ring.olean').exists(),'Lean required')
    def test_real_kernel_rejects_wrong_coefficient(self):
        source,names=e.generate('network',dict(numerator=[[-.02,[1]]],denominator=[]))
        result,log=e.lean.compile_claims(source,names)
        self.assertIsNone(result)
        self.assertIn('error:',log)
        self.assertIn('ring_survivors',log)

    def test_revision_without_git_executable(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            olean=root/'.lake/build/lib/lean/Mathlib/Data/Nat/Basic.olean'
            olean.parent.mkdir(parents=True)
            olean.touch()
            (root/'lean-toolchain').write_text('test')
            (root/'.git').mkdir()
            (root/'.git/HEAD').write_text('c'*40)
            with patch.object(e.lean,'MATH',root),patch.object(e.lean,'LEAN','lean'),patch.object(
                    e.lean.subprocess,'check_output',side_effect=['test',FileNotFoundError]):
                self.assertEqual(e.lean.environment()['mathlib'],'c'*40)
