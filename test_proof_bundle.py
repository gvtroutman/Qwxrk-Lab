import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import proof_bundle as b


class ProofBundleTests(unittest.TestCase):
    def setUp(self):
        self.inputs=dict(studies=dict(galaxy=dict(cases=[dict(featureCount=3,responseCount=4)])))

    def test_axiom_audit(self):
        clean="'lemma' does not depend on any axioms"
        self.assertEqual(b.audit(clean,['lemma']),dict(lemma=[]))
        self.assertEqual(b.audit("'lemma' depends on axioms: [propext]",['lemma']),dict(lemma=['propext']))
        for log in ('',clean+'\n'+clean,clean+'\nsorry',"'lemma' depends on axioms: [invented]",
                    "'lemma' depends on axioms: [sorryAx]", "'other' does not depend on any axioms"):
            self.assertIsNone(b.audit(log,['lemma']))

    def test_unavailable(self):
        with patch.object(b,'LEAN',None):
            result,sources=b.build(self.inputs)
        self.assertEqual(result['modules']['galaxy']['status'],'unavailable')
        self.assertIn('galaxy',sources)

    def test_no_free_text_in_lean(self):
        self.inputs['studies']['galaxy']['cases'][0]['featureCount']='0\naxiom bypass : False'
        result,sources=b.build(self.inputs)
        self.assertFalse(sources)
        self.assertEqual(result['modules']['galaxy']['status'],'invalid input')

    def test_archive_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(b,'environment',return_value={'lean':'test'}), patch.object(
                b,'compile_claims',side_effect=lambda code,names:({n:[] for n in names},'')):
            root=Path(tmp)
            result,sources=b.build(self.inputs)
            (root/'inputs.json').write_text(json.dumps(self.inputs))
            (root/'proofs.json').write_text(json.dumps(result))
            (root/'proofs').mkdir()
            file=root/'proofs/galaxy.lean'
            file.write_bytes(sources['galaxy'].encode())
            self.assertTrue(b.replay(root))
            file.write_bytes(b'-- modified')
            self.assertFalse(b.replay(root))
            file.write_bytes(sources['galaxy'].encode())
            self.inputs['studies']['galaxy']['cases'][0]['title']='another case'
            (root/'inputs.json').write_text(json.dumps(self.inputs))
            self.assertFalse(b.replay(root))

    @unittest.skipUnless(b.LEAN and (b.MATH/'.lake/build/lib/lean/Mathlib/Data/Nat/Basic.olean').exists(),'Lean required')
    def test_invalid_endpoint_isolated(self):
        self.inputs['studies']['lattice']=dict(cases=[dict(view=[[0,16]])])
        result,_=b.build(self.inputs)
        self.assertEqual(result['modules']['lattice']['status'],'failed')
        self.assertEqual(result['modules']['galaxy']['status'],'checked')


if __name__=='__main__':
    unittest.main()
