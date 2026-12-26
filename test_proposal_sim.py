import json
import sqlite3
import unittest
from contextlib import closing

import approaches
import proposal_sim as sim


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.brief=dict(name='Kinetoscope',comparison=dict(
            control=dict(normal=.5,stress=.6,challenge=.8),target=.5,
            direction='reduce',units='frame error'))
        self.plan=dict(op='x*(1-u*a)',a=[0,.5],assumptions='Fraction of offset absorbed by compliance')
        self.idea=dict(op='Compliant hinge',why='Absorb reversal shock',test='Compare against rigid mount')

    def test_paired(self):
        result=sim.run(self.brief,self.plan,4)
        self.assertEqual(result,sim.run(self.brief,self.plan,4))
        self.assertEqual(result['joint'],result['rows'][2]['qualifying'])
        self.assertGreater(result['joint'],0)
        self.assertLess(result['joint'],1024)
        self.assertEqual(result['rows'][0]['qualifying'],1024)
        self.assertAlmostEqual(result['rows'][0]['modified']/.5,result['rows'][2]['modified']/.8)
        changed=dict(self.plan,op='x*(1+u*a)',direction='increase',target=99)
        self.assertEqual(sim.run(self.brief,changed,4)['joint'],0)

    def test_invalid(self):
        for expr in ['x*.1','0','x*(1-u)+u*a','a*u+x+1','__import__("os")','x/(1-u)','x*(1-u*9*a)']:
            with self.subTest(expr=expr),self.assertRaises((ValueError,FloatingPointError,ZeroDivisionError)):
                sim.run(self.brief,dict(self.plan,op=expr),5)
        with self.assertRaises(ValueError):
            sim.run(self.brief,dict(self.plan,a=[.1,8]),1)

    def test_estimator(self):
        brief=dict(name='Earth-coupled transmission')
        answer=dict(op='x-r',assumptions='Reference channel tracks interference')
        result=sim.run(brief,answer,12)
        self.assertEqual(result,sim.run(brief,answer,12))
        self.assertLess(result['rows'][0]['modified'],result['rows'][0]['control'])
        self.assertNotIn('passes',result)
        for expr in ['truth','r','x','x+0*r']:
            with self.assertRaises(ValueError):sim.run(brief,dict(answer,op=expr),12)
        with self.assertRaises(ValueError):
            sim.estimator(brief,[dict(simulation=result)],lambda _:answer)

    def test_queue(self):
        with closing(sqlite3.connect(':memory:')) as db:
            approaches.setup(db)
            db.executescript('CREATE TABLE schedule(enabled INTEGER); INSERT INTO schedule VALUES(0);')
            db.execute("INSERT INTO idea_queue VALUES('a',?,0,0,'')",(json.dumps(self.brief),))
            db.execute("INSERT INTO ideas VALUES('a',1,?)",(json.dumps(self.idea),))
            db.commit()
            sim.work(db,lambda _:self.fail('Paused'),print)
            with db:db.execute('UPDATE schedule SET enabled=1')
            sim.work(db,lambda _:dict(self.plan,op='x*0'),lambda _:None)
            row=approaches.prior(db,'a')[0]
            self.assertIn('problem',row)
            row['retryAt']=0
            with db:db.execute('UPDATE ideas SET item=?',(json.dumps(row),))
            def retry(prompt):
                self.assertIn(row['problem'],prompt)
                self.assertFalse(db.in_transaction)
                return self.plan
            sim.work(db,retry,lambda _:None)
            saved=approaches.prior(db,'a')[0]
            self.assertIn('simulation',saved)
            self.assertNotIn('problem',saved)
            sim.work(db,lambda _:self.fail('Duplicate work'),print)
