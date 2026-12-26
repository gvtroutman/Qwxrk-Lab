import sqlite3
import threading
import unittest
from unittest.mock import patch
import formal as f
import investigations as lab


class Investigation(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        f.setup(self.db)
        self.db.execute('CREATE TABLE settings(name TEXT,enabled INTEGER)')
        self.lock=threading.RLock()
        self.old=f.runtime.copy()
        self.addCleanup(f.runtime.update,self.old)
        f.register(self.db,'bound <= 4 0','shape','test','model',1,'Experimentally supported')

    def test_feedback_and_revision(self):
        prompts=[]
        actions=iter(['layers','upper44','grow','omega','rewrite'])
        def ask(prompt):
            prompts.append(prompt)
            return {'op':next(actions)}
        with patch.object(f,'check',side_effect=[(False,'error: missing identity'),(True,'checked')]):
            lab.investigate(self.db,self.lock,21,ask,'test')
        report=f.archive(self.db)
        self.assertIn('Counterexample: A=298',prompts[1])
        self.assertIn('missing identity',prompts[-1])
        self.assertIn('missing identity',str(report['experiments'][0]['feedback']))
        self.assertEqual([r['status'] for r in report['claims']],['Disproven','Formally proven'])
        self.assertEqual(report['counterexamples']['bound <= 4 0']['area'],298)
        self.assertEqual(len(report['attempts']),2)
        self.assertEqual(len(report['experiments']),5)

    def test_pause_and_resume(self):
        def pause(prompt):
            self.db.execute("INSERT INTO settings VALUES('shape',0)")
            return {'op':'layers'}
        lab.investigate(self.db,self.lock,2,pause,'test')
        self.assertFalse(lab.steps(self.db))
        self.db.execute('UPDATE settings SET enabled=1')
        lab.investigate(self.db,self.lock,3,lambda p:{'op':'layers'},'test')
        self.assertEqual(len(lab.steps(self.db)),1)
        prompts=[]
        lab.investigate(self.db,self.lock,4,lambda p:prompts.append(p) or {'op':'unknown'},'test')
        self.assertIn('Counterexample:',prompts[0])
        self.assertEqual(len(lab.steps(self.db)),1)

    def test_reject_unknown_command(self):
        with self.assertRaises(ValueError):
            lab.pick(lambda prompt:{'op':'run shell'},'test',lab.TOOLS,[])
        with self.assertRaises(KeyError):
            lab.experiment('unknown',1,('<=',4,0))
