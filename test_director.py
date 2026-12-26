"""Isolated director scheduling, commitment and replay checks."""
import copy
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import director as d


class Director(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        plan=d.lab.prepare(d.lab.protocol())
        cls.transfers=dict(plan=plan,commitment=d.digest(plan),result=d.lab.evaluate(plan))

    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        case=dict(title='TIC test',rawDepths=[500]*4,depths=[200]*4)
        self.inputs=dict(studies=dict(tess=dict(cases=[case])))
        modules={n:dict(errors=[],flagged=[],reported=4,assumption='Fixture') for n in d.lab.LABS}
        modules['tess']=dict(errors=[],flagged=['TIC test'])
        self.audit=dict(modules=modules,errors=[],snapshot='test')
        self.stress=dict(modules={})
        self.args=(self.inputs,self.audit,self.transfers,self.stress)

    def cycle(self,budget=200,disabled=()):
        return d.run(self.root,*self.args,dict(budget=budget,disabled=list(disabled)))

    def test_budget_carry_and_replay(self):
        first=self.cycle()
        self.assertEqual(first['spent'],198)
        self.assertEqual([j['name'] for j in first['jobs'][:3]],['tess','thermal','network'])
        self.assertEqual(first['jobs'][0]['result']['both'],3)
        self.assertEqual(d.replay(first,*self.args),2)
        second=self.cycle()
        self.assertEqual(second['spent'],192)
        self.assertEqual(second['jobs'][2]['allocation'],192)
        self.assertEqual(first['jobs'][1]['result'],second['jobs'][1]['result'])
        self.assertEqual(d.replay(second,*self.args),3)
        changed=copy.deepcopy(second)
        changed['jobs'][0]['result']['both']=0
        with self.assertRaisesRegex(ValueError,'result changed'):
            d.replay(changed,*self.args)
        with patch.object(d,'compute',side_effect=AssertionError('unexpected work')):
            self.assertEqual(self.cycle(0)['spent'],0)

    def test_disabled_and_integrity_gate(self):
        with patch.object(d,'compute',side_effect=AssertionError('unexpected work')):
            self.assertFalse(self.cycle(disabled=[*d.lab.LABS,'tess'])['jobs'])
            self.audit['errors']=['Bad report']
            stopped=self.cycle()
            self.assertEqual(stopped['spent'],0)
            self.assertTrue(stopped['blocked'])
            self.assertFalse(stopped['jobs'])
        with self.assertRaises(ValueError):
            self.cycle(-1)

    def test_holdout_disjoint(self):
        for name in d.lab.LABS:
            plan=d.matched(name,self.transfers)
            old=self.transfers['plan']
            original={d.lab.identity(name,v) for pool in [old['targets'][name],old['sources'][name]['train']]
                      for pair in pool for v in pair}
            fresh={d.lab.identity(name,v) for pair in plan['pairs'] for v in pair}
            self.assertFalse(original & fresh)
            self.assertEqual(len(fresh),192)

    def test_interrupt_and_tamper(self):
        with patch.object(d,'compute',side_effect=InterruptedError):
            with self.assertRaises(InterruptedError):
                self.cycle()
        with closing(sqlite3.connect(self.root/'director.sqlite')) as db,db:
            locked,result=db.execute('SELECT locked,result FROM followups').fetchone()
            self.assertIsNone(result)
            self.assertEqual(self.cycle(6)['jobs'][0]['locked'],locked)
            db.execute("UPDATE followups SET result=?", (json.dumps(dict(answer={},digest='wrong')),))
        with self.assertRaisesRegex(ValueError,'evidence changed'):
            self.cycle()
