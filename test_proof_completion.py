from unittest import TestCase
from unittest.mock import patch

import proof_completion as p
from test_expansion_proofs import experiment


class CompletionTests(TestCase):
    def setUp(self):
        self.a = dict(expansion=dict(experiments=[experiment('thermal','layers'),experiment('network','components')]))
        modules,_ = p.base.prepare(self.a)
        for r in modules.values():
            r.update(status='checked',axioms={k:[] for k in r['claims']})
        self.a['expansionProofs'] = dict(modules=modules,environment=dict(lean='fixture'))

    def checked(self):
        def compile_claims(source,names):
            self.assertNotIn('sorry',source)
            self.assertEqual(source.count('#print axioms'),len(names))
            return {k:['propext'] for k in names},''
        with patch.object(p.base.lean,'environment',return_value=dict(lean='fixture')), \
                patch.object(p.base.lean,'compile_claims',side_effect=compile_claims):
            self.a['proofCompletion'],files = p.build(self.a)
        return {'proofs/'+k+'.lean':v.encode() for k,v in files.items()}

    def test_claims_and_binding(self):
        files = self.checked()
        p.validate(self.a,files.__getitem__)
        html = p.page(self.a['proofCompletion'])
        self.assertIn('9 supporting theorems checked',html)
        self.assertIn('Still open',html)
        self.assertIn('conductance_inverse',html)
        self.assertIn('chord_connectivity',html)
        self.a['expansionProofs']['modules']['thermal']['plan'] = 'changed'
        with self.assertRaises(ValueError):
            p.validate(self.a,files.__getitem__)

    def test_rejected_source_and_axioms(self):
        files = self.checked()
        key = 'proofs/completion_network.lean'
        with patch.dict(files,{key:files[key]+b'--changed'}):
            with self.assertRaises(ValueError):
                p.validate(self.a,files.__getitem__)
        self.a['proofCompletion']['modules']['network']['axioms']['chord_connectivity'] = ['sorryAx']
        with self.assertRaises(ValueError):
            p.validate(self.a,files.__getitem__)

    def test_unchecked_parent_and_missing_lean(self):
        self.a['expansionProofs']['modules']['thermal']['status'] = 'unproved'
        with patch.object(p.base.lean,'environment',return_value=None):
            report,files = p.build(self.a)
        self.assertEqual(set(files),{'completion_network'})
        self.assertEqual(report['modules']['thermal']['status'],'ineligible')
        self.assertEqual(report['modules']['network']['status'],'unavailable')
        self.assertIn('0 supporting theorems checked',p.panel(report))

    def test_missing_target_and_failed_compilation(self):
        with patch.object(p.base.lean,'environment',return_value=dict(lean='fixture')), \
                patch.object(p.base.lean,'compile_claims',side_effect=[(None,'<error>'),OSError()]):
            report,_ = p.build(self.a)
        self.assertIn('&lt;error&gt;',p.panel(report))
        self.assertEqual(report['modules']['thermal']['status'],'unproved')
        self.assertEqual(report['modules']['network']['status'],'unavailable')
        del self.a['expansionProofs']['modules']['network']['claims']['bridge_accounting']
        with self.assertRaises(ValueError):
            p.prepare(self.a)
