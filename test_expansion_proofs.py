from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch

import expansion_proofs as proofs


def experiment(name,rule,verdict='Supported on sampled simulations'):
    plan = dict(module=name,selected=rule)
    return dict(plan=plan,id=proofs.digest(plan),result=dict(verdict=verdict))


class ExpansionProofTests(TestCase):
    def setUp(self):
        self.a = dict(expansion=dict(experiments=[experiment('thermal','layers'),experiment('network','components')]))

    def checked(self):
        def compile_claims(code,names):
            self.assertNotIn('sorry',code)
            self.assertEqual(code.count('#print axioms'),len(names))
            return {name:['propext'] for name in names},''
        with patch.object(proofs.lean,'environment',return_value=dict(lean='test')), \
                patch.object(proofs.lean,'compile_claims',side_effect=compile_claims):
            report,files = proofs.build(self.a)
        self.a['expansionProofs'] = report
        return {'proofs/'+k+'.lean':v.encode() for k,v in files.items()}

    def test_scope_and_replay_metadata(self):
        files = self.checked()
        proofs.validate(self.a,files.__getitem__)
        page = proofs.page(self.a['expansionProofs'])
        self.assertIn('7 Lean theorems checked',page)
        self.assertIn('two-sided inverse',page)
        self.assertIn('distinct component',page)
        files['proofs/expansion_network.lean'] += b'--changed'
        with self.assertRaises(ValueError):
            proofs.validate(self.a,files.__getitem__)

    def test_tampering(self):
        files = self.checked()
        for key,value in [('axioms',{}),('sha256','wrong'),('claims',{}),('simulation','other')]:
            changed = deepcopy(self.a)
            changed['expansionProofs']['modules']['thermal'][key] = value
            with self.assertRaises(ValueError):
                proofs.validate(changed,files.__getitem__)
        self.a['expansionProofs']['modules']['network']['axioms']['bridge_pairs'] = ['sorryAx']
        with self.assertRaises(ValueError):
            proofs.validate(self.a,files.__getitem__)
        self.a['expansion']['experiments'][0]['plan']['selected'] = 'other'
        with self.assertRaises(ValueError):
            proofs.prepare(self.a)

    def test_ineligible_and_unavailable(self):
        self.a['expansion']['experiments'] = [experiment('thermal','uniform'),experiment('network','components','Expansion unsuccessful')]
        with patch.object(proofs.lean,'environment',side_effect=AssertionError):
            report,files = proofs.build(self.a)
        self.assertFalse(files)
        self.assertTrue(all(row['status']=='ineligible' for row in report['modules'].values()))
        self.a['expansion']['experiments'] = [experiment('thermal','layers')]
        with patch.object(proofs.lean,'environment',return_value=None):
            report,files = proofs.build(self.a)
        self.assertEqual(report['modules']['thermal']['status'],'unavailable')
        self.assertIn('expansion_thermal',files)

    def test_compiler_failure_does_not_promote(self):
        with patch.object(proofs.lean,'environment',return_value=dict(lean='test')), \
                patch.object(proofs.lean,'compile_claims',side_effect=[(None,'<error>'),OSError()]):
            report,files = proofs.build(self.a)
        self.assertEqual(report['modules']['thermal']['status'],'unproved')
        self.assertEqual(report['modules']['network']['status'],'unavailable')
        self.assertIn('&lt;error&gt;',proofs.page(report))
