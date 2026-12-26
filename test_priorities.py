"""Knowledge-aware scheduling and offline replay."""
import copy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import director as d
import research_priorities as priorities


class Scheduling(TestCase):
    def setUp(self):
        self.t={'plan':{'protocol':{'code':{'solver':'v1'}}}}
        self.plan=dict(kind='transfer',rules={'lattice':dict(index=0,direction=-1)},
                       setting=.08,original={'lattice':'Transferred'})
        self.fact=dict(kind='Transfer',module='thermal',origin='lattice',id='a',
                       status='Reversed',rule=[0,-1],setting=.08,model=d.digest({'solver':'v1'}))
        self.work=dict(review=[dict(name='thermal')],blocked=[],jobs=[
            dict(plan=self.plan,name='thermal',id='1',priority=90,activeSources=['lattice']),
            dict(plan=dict(kind='windows'),name='tess',id='2',priority=100)])

    def ranked(self,facts,disabled=()):
        return priorities.prioritize(copy.deepcopy(self.work),dict(facts=facts),self.t,disabled)

    def test_matched_opposition_preempts_routine_work(self):
        ranked=self.ranked([self.fact])
        self.assertEqual(ranked['jobs'][0]['conflicts'],['lattice'])
        self.assertEqual(ranked['review'][0]['questions'][0]['records'],['a'])

    def test_scope_and_pauses(self):
        for change in [dict(rule=[0,1]),dict(setting=.1),dict(model='v2'),dict(origin='water')]:
            self.assertEqual(self.ranked([dict(self.fact,**change)])['jobs'][0]['name'],'tess')
        for paused in ['thermal','lattice']:
            self.assertFalse(self.ranked([self.fact],[paused])['review'][0]['questions'])

    def test_unanswered_is_not_opposition(self):
        self.plan['original']['lattice']='Inconclusive'
        self.work['jobs'][0]['priority']=40
        ranked=self.ranked([dict(self.fact,status='Inconclusive')])
        self.assertEqual(ranked['jobs'][1]['priority'],75)
        self.assertNotIn('conflicts',ranked['jobs'][1])

    def test_archive_and_integrity(self):
        inputs=dict(studies=dict(tess=dict(cases=[dict(title='a',rawDepths=[1,2],depths=[3,4])])))
        audit=dict(snapshot='s',errors=[],modules=dict(tess=dict(errors=[],flagged=['a'])))
        args=inputs,audit,self.t,dict(modules={})
        job=d.queue(*args,[])['jobs'][0]
        saved=dict(source='pinned',result=d.compute(job['plan']),locked='2026-01-01',scored='2026-01-02')
        memory=dict(facts=[],saved={job['id']:saved})
        policy=dict(budget=0,disabled=[],memory=memory,memoryHash=d.digest(memory))
        with TemporaryDirectory() as root,patch.object(d,'compute',side_effect=AssertionError):
            result=d.run(Path(root),*args,policy)
            self.assertEqual(result['jobs'][0]['source'],'pinned')
            self.assertEqual(result['spent'],0)
        self.assertEqual(d.replay(result,*args),1)
        memory['facts'].append(self.fact)
        with self.assertRaisesRegex(ValueError,'knowledge snapshot'):
            d.replay(result,*args)

    def test_demo_never_loaded(self):
        with patch('knowledge_base.sync'),patch('knowledge_base.query',return_value=dict(entries=[dict(scope='Demonstration')])) as read:
            self.assertEqual(priorities.snapshot(None),dict(facts=[],saved={}))
            self.assertEqual(read.call_count,1)

    def test_integrity_gate(self):
        self.work.update(blocked=['Mismatch'],jobs=[])
        self.assertEqual(self.ranked([self.fact]),self.work)
