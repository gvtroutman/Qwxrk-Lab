import json
import sqlite3
import threading
import unittest
from unittest.mock import patch
import formal as f


class Proofs(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.execute('CREATE TABLE settings(name TEXT, enabled INTEGER)')
        f.setup(self.db)
        self.lock = threading.RLock()

    def test_geometry_keys(self):
        self.assertEqual(f.geometry_key(dict(area_coefficients=[2,2])), 'identity')
        self.assertIsNone(f.geometry_key(dict(area_coefficients=[2,1])))
        self.assertIsNone(f.geometry_key(dict(inputs=['views'], determines='area')))

    def test_rejection_retry_and_archive(self):
        f.register(self.db,'color','color','Bound','Model lemma',None,'Conjectured')
        with patch.object(f,'check',side_effect=[(False,'failed'),(True,'checked')]) as check:
            for _ in range(2):
                f.prove(self.db,self.lock,'color','(n : Nat) : n = n',['decide','rfl'],False)
            self.assertEqual(check.call_count,2)
        result=f.archive(self.db)
        self.assertEqual(result['claims'][0]['status'],'Formally proven')
        self.assertEqual([r['accepted'] for r in result['attempts']],[0,1])
        self.assertEqual(result['claims'][0]['file'],2)

    def test_local_proposals(self):
        with patch.object(f,'AI','http://127.0.0.1:8000/v1'),patch.object(f,'MODEL','test'):
            with patch.object(f,'suggest',return_value=dict(op='>=',a=3,b=1,plan='rewrite')):
                self.assertEqual(f.proposal([])[0],('>=',3,1))
            with patch.object(f,'suggest',return_value=dict(op='>=',a='sorry',b=1)):
                self.assertEqual(f.proposal([])[1],'Rule search')
        with patch.object(f,'AI','http://example.org'):
            with self.assertRaises(ValueError):
                f.suggest('unused')

    def test_pinned_inference(self):
        url='http://100.64.0.2:1234/v1'
        with patch.object(f,'AI',url), patch.object(f,'MODEL','qwen3.5-9b-deepseek-v4-flash'), patch.object(f,'build_opener') as opener:
            with patch.object(f,'local_ai',dict(url='http://100.64.0.3:1234/v1')):
                with self.assertRaises(ValueError):
                    f.suggest('unused')
                opener.assert_not_called()
            with patch.object(f,'local_ai',dict(url=url)):
                connection=opener.return_value.open
                reply=connection.return_value.__enter__.return_value
                reply.read.return_value=json.dumps(dict(choices=[dict(text='<=","a":4,"b":0,"plan":"rewrite"')])).encode()
                self.assertEqual(f.proposal([])[0],('<=',4,0))
                self.assertEqual(connection.call_args.args[0].full_url,url+'/completions')
                connection.side_effect=TimeoutError()
                self.assertEqual(f.proposal([])[1],'Rule search')

    def test_disproof(self):
        witness = f.screen(1,('<=',2,0))
        self.assertGreater(witness['area'],2*witness['footprint'])
        self.assertIsNone(f.screen(1,('>=',2,0)))

    @unittest.skipUnless(f.LEAN and (f.MATH/'.lake/build/lib/lean/Mathlib/Data/Nat/Basic.olean').exists(),'Lean and Mathlib required')
    def test_kernel(self):
        for tactic in ['sorry','rfl']:
            self.assertFalse(f.check(f.source(': False',tactic))[0])
        for key,(_,statement,tactic) in f.GEOMETRY.items():
            with self.subTest(key=key):
                passed,log=f.check(f.source(statement,tactic,True))
                self.assertTrue(passed,log)
        for key,(_,statement) in f.MODELS.items():
            with self.subTest(key=key):
                passed,log=f.check(f.source(statement,f.SPECIAL.get(key,'omega')))
                self.assertTrue(passed,log)
