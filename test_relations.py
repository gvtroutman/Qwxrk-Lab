import unittest
import sqlite3
import threading
from unittest.mock import patch
from itertools import product
import formal as f
import relations as r


class Relations(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        f.setup(self.db)
        self.db.execute('CREATE TABLE settings(name TEXT,enabled INTEGER)')
        self.lock=threading.RLock()

    def test_path_enclosing_cell(self):
        cells=next(r.families('shell',1))
        row=r.metrics(cells)
        r.verify(cells,row)
        self.assertEqual([row[k] for k in 'VECHD'],[11,10,0,1,2])
        self.assertFalse(r.holds(('implies','H','C'),row))
        self.assertIsNone(r.holds(('implies','C','H'),row))
        with self.assertRaises(ValueError):
            r.verify(cells,dict(row,H=0))

    def test_exact_ratios(self):
        for dims in [(2,2,2),(2,3,4)]:
            row=r.metrics(tuple(product(*map(range,dims))))
            self.assertEqual(r.ratios(row)['projection'],1)
            self.assertEqual(r.ratios(row)['compactness']==216,dims[0]==dims[2])
        self.assertEqual({rule[0] for rule,title in r.learn().values()},
                         {'identity','mod','ratio','equality','implies'})

    def test_replay_and_retention(self):
        r.challenge(self.db,self.lock,42,'shell')
        saved=f.archive(self.db)
        r.challenge(self.db,self.lock,43,'shell')
        self.assertEqual(saved['relation_checks'],f.archive(self.db)['relation_checks'])
        r.challenge(self.db,self.lock,45,'growth')
        self.assertEqual(saved['counterexamples'],f.archive(self.db)['counterexamples'])
        for k,w in saved['counterexamples'].items():
            import json
            self.assertFalse(r.holds(json.loads(k[9:]),w))
            r.verify(tuple(map(tuple,w.pop('cells'))),w)

    def test_tools(self):
        for tool in r.TARGETS:
            self.assertEqual(list(r.families(tool,12)),list(r.families(tool,12)))
            for cells in r.families(tool,12):
                row=r.metrics(cells)
                r.verify(cells,row)
                if tool=='branch':self.assertEqual(row['C'],0)

    def test_team(self):
        from contextlib import nullcontext
        r.challenge(self.db,self.lock,1,'shell')
        from research_team import ROLES
        with patch('research_team.session',return_value=nullcontext(ROLES.get)), patch.object(f,'suggest',return_value={'op':'0'}),patch.object(f,'check',return_value=(True,'verified')):
            r.team_round(self.db,self.lock,51,True)
        log=f.archive(self.db)['experiments']
        self.assertEqual({x['model'] for x in log},set(ROLES.values()))
        self.assertEqual(log[1]['feedback'],[])
        self.assertEqual(log[0]['result'].split('. ')[-1],'Formally proven')
