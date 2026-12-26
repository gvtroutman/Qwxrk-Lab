"""Bounded campaigns, negative results, interruption and replay."""
import copy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import director as d
import campaign_studies as c


class CampaignTests(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        memory=dict(saved={},facts=[dict(id='failure',kind='Stress test',module='thermal',
                                        status='Counterexample',detail='Earlier loss',title='Thermal')])
        self.policy=dict(campaigns=True,disabled=[],memory=memory,memoryHash=d.digest(memory),budget=544)
        case=dict(rank=1,reproduced=True,design=[1,0]*6,stress=None,
                  sweep=dict(counts=dict(loss=1,unresolved=0),worst=dict(setting=.64),
                             parameter='conductance',rows=[dict(setting=.64)]))
        stress=dict(modules=dict(thermal=dict(control='Flat plate',baseline=[0]*12,cases=[case])))
        module=dict(flagged=[],reported=3,assumption='test',errors=[])
        audit=dict(snapshot='s',errors=[],modules=dict(thermal=module))
        self.args=({},audit,dict(plan=dict(protocol=dict(code={}))),stress)
        bypass=patch.object(d,'matched',return_value=dict(rules={}))
        bypass.start()
        self.addCleanup(bypass.stop)

    def run_report(self,**options):
        return d.run(self.root,*self.args,dict(self.policy,**options))

    def test_resume_and_budget(self):
        first=self.run_report(budget=20)
        self.assertEqual([j['state'] for j in first['jobs']],['Recorded','Deferred'])
        self.assertEqual(d.replay(first,*self.args),1)
        second=self.run_report(budget=20)
        self.assertEqual(second['spent'],20)
        self.assertEqual(second['jobs'][1]['id'],first['jobs'][1]['id'])
        final=self.run_report(budget=20)
        self.assertEqual(final['jobs'][-1]['result']['decision'],'Round limit reached')
        self.assertEqual(d.replay(final,*self.args),3)
        with patch.object(c,'evaluate',side_effect=AssertionError):
            self.assertEqual(self.run_report()['spent'],0)
        plans=[j['plan'] for j in final['jobs']]
        keys=[c.identity('thermal',v) for p in plans for v in p['candidates']]
        self.assertEqual(len(set(keys)),12)
        self.assertTrue(all(sum(v)==6 for v in keys))
        for a,b in zip(final['jobs'],plans[1:]):
            self.assertEqual(b['parent'],a['plan']['candidates'][a['result']['best']])
        final['jobs'].pop()
        with self.assertRaises(ValueError):
            d.replay(final,*self.args)

    def test_reserve_only_once(self):
        def methods(name,v,x):
            score=float(any(v) and x in (.08,.16,.32,.64))
            return dict(primary=lambda:score,independent=lambda:score)
        with patch.object(c.lab.solver_bench,'methods',side_effect=methods):
            report=self.run_report()
            self.assertEqual(d.replay(report,*self.args),2)
        first,second=report['jobs']
        self.assertEqual(report['spent'],44)
        self.assertEqual(second['plan']['candidates'],[first['plan']['candidates'][0]])
        self.assertFalse(set(first['plan']['settings']) & set(second['plan']['settings']))
        self.assertEqual(second['result']['decision'],'Failed reserved settings')

    def test_pass(self):
        def methods(name,v,x):
            return dict(primary=lambda:float(any(v)),independent=lambda:float(any(v)))
        with patch.object(c.lab.solver_bench,'methods',side_effect=methods):
            report=self.run_report()
        self.assertEqual(len(report['jobs']),2)
        self.assertEqual(report['jobs'][-1]['result']['decision'],'Passed reserved settings')

    def test_controls(self):
        self.assertFalse(self.run_report(campaigns=False)['jobs'])
        self.assertFalse(self.run_report(disabled=['thermal'])['jobs'])
        self.assertEqual(self.run_report(budget=0)['jobs'][0]['state'],'Deferred')
        self.args[1]['errors'].append('bad')
        self.assertFalse(self.run_report()['jobs'])

    def test_solver_disagreement_stops_chain(self):
        with patch.object(c.lab.solver_bench,'methods',return_value=dict(a=lambda:0,b=lambda:1)):
            data=self.run_report()
        self.assertEqual(len(data['jobs']),1)
        self.assertIn('error',data['jobs'][0]['result'])
        with self.assertRaises(ValueError):
            d.replay(data,*self.args)

    def test_interruption_and_tamper(self):
        with patch.object(c,'evaluate',side_effect=InterruptedError):
            with self.assertRaises(InterruptedError):
                self.run_report()
        data=self.run_report()
        self.assertEqual(data['spent'],60)
        changed=copy.deepcopy(data)
        changed['jobs'][1]['plan']['parent'][0]+=1
        with self.assertRaises(ValueError):
            d.replay(changed,*self.args)
