import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import historical as h

PAGE=dict(pageid=7,lastrevid=11,title='Model engine',
          extract='The 1890 engine project was abandoned due to lack of investment.')


class HistoryTests(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder=Path(folder.name)
        self.worker=h.History(self.folder)

    def test_screen(self):
        self.assertEqual(h.screen(PAGE)['topic'],'Funding')
        for text in ['The 2009 engine was abandoned.', 'The 1890 engine was not abandoned.',
                     'The 1880 prototype worked.', 'The 1912 military prototype was abandoned.']:
            self.assertIsNone(h.screen(dict(PAGE,extract=text)))
        page=dict(PAGE,extract='An unsuccessful mining machine ran in 1899.\nIn 1900 the engine was a commercial failure.')
        self.assertEqual(h.screen(page,'engine "commercial failure"')['topic'],'Economics')

    @patch('formal.AI','')
    def test_resume_and_deduplicate(self):
        requests=[]
        def fetch(url,**args):
            requests.append(args)
            if url==h.WIKI:
                return {'query':{'pages':[PAGE]},'continue':{'gsroffset':1}}
            return {'message':{'items':[dict(title=['Model engine economics'],DOI='10.1/a'),
                                         dict(title=['Unrelated'],DOI='10.1/b')]}}
        with patch.object(h,'fetch',fetch):
            self.worker.tick()
            self.worker.tick()
            self.assertEqual(len(requests),2)
            self.worker.toggle()
            worker=h.History(self.folder)
            self.assertFalse(worker.state()['enabled'])
            worker.tick()
            self.assertEqual(len(requests),2)
            worker.toggle()
            worker.tick()
            state=worker.state(True)
            self.assertEqual((state['count'],state['checked']),(1,1))
            self.assertEqual(requests[-1]['gsrsearch'],h.QUERIES[1])
            item=state['leads'][0]
            self.assertEqual(len(item['papers']),1)
            self.assertEqual([x['mean'] for x in item['simulation']['endpoints']],[0,50])
            with h.closing(sqlite3.connect(worker.path)) as db:
                worker.discover(db,0)
                self.assertEqual(requests[-1]['gsroffset'],1)

    @patch('formal.AI','')
    def test_timeout_preserves_lead(self):
        with patch.object(h,'fetch',side_effect=[{'query':{'pages':[PAGE]}},TimeoutError()]),patch.object(h,'simulate',return_value={'reason':'Unavailable'}):
            self.worker.tick()
        self.assertIn('Crossref',self.worker.state()['leads'][0]['errors'][0])
        self.worker.toggle()
        self.worker.toggle()
        with patch.object(h,'fetch',side_effect=TimeoutError()):
            self.worker.tick()
        self.assertIn('Wikipedia',self.worker.state()['error'])
        self.assertEqual(self.worker.state()['count'],1)

    @patch('formal.AI','http://localhost')
    @patch('formal.MODEL','test')
    @patch('formal.TEAM',False)
    def test_review(self):
        with patch('formal.suggest',return_value={'op':'What if the demo were smaller?', 'evidence':'Look for budgets.'}):
            self.assertEqual(h.simulate(h.screen(PAGE))['evidence'],'Look for budgets.')
        with patch('formal.suggest',return_value={'op':123}):
            report=h.simulate(h.screen(PAGE))
        self.assertIn('fallback',report)
        self.assertEqual(report['result']['trials'],1024)
        json.dumps(report,allow_nan=False)

    def test_modern_sweeps(self):
        for name in ['Kinetoscope','History of videotelephony',
                     'Blickensderfer typewriter','History of wind power','Rotating magnetic field',
                     'Platinum filaments','Underwater mail']:
            report=h.modern.design(name)
            best=report['selected']
            self.assertGreater(report['tried'],report['passed'])
            self.assertEqual(best['passes'],report['passed']>0)
            self.assertEqual(best['passes'],name!='Underwater mail')
            for field in ['normal','stress']:
                value=best[field]
                self.assertEqual(value<=report['target'] if report['condition']=='<=' else value>=report['target'],
                                 best['passes'])
        for title in ['Wardenclyffe Tower','World Wireless System','George Bennett Bowell','USS Plunger (1895)']:
            self.assertNotIn('selected',h.modern.design(title))
        self.assertAlmostEqual(h.modern.design('World Wireless System')['requiredEfficiency'],.04)
        result=h.modern.design('Platinum filaments')
        self.assertAlmostEqual(result['geometry']['lengthRatio']*result['geometry']['currentDensityRatio'],1)
        self.assertLessEqual(result['geometry']['currentDensityRatio'],2)
        self.assertIn('three-column',h.modern.design('Kinetoscope')['scope'])
        self.assertIsNone(h.modern.design('Unknown invention'))

    @patch('historical.fetch',side_effect=AssertionError('unexpected network request'))
    def test_backfill(self,fetch):
        lead=dict(title='Kinetoscope',passage='Home Projecting Kinetoscope',modern={'version':1,'name':'Digital projector'},found=1,simulation={'seed':42})
        with h.closing(sqlite3.connect(self.worker.path)) as db,db:
            db.execute('INSERT INTO pages VALUES(1,2,?,9999999999,0)',(json.dumps(lead),))
            db.execute('UPDATE schedule SET due=9999999999')
        self.worker.tick()
        saved=self.worker.state(True)['leads'][0]
        self.assertTrue(saved.pop('modern')['selected']['passes'])
        lead.pop('modern')
        self.assertEqual(saved,lead)
        fetch.assert_not_called()

    @patch('formal.AI','http://localhost')
    @patch('formal.MODEL','test')
    @patch('formal.TEAM',False)
    def test_unscored_concept(self):
        with patch('formal.suggest',return_value={'op':'engine','test':'timing'}):
            result=h.modern.proposal(h.screen(PAGE))
        self.assertIn('timing',result['test'])
        self.assertNotIn('passed',result)
        with patch('formal.suggest',return_value={'op':'LED replacement','test':'timing'}):
            self.assertEqual(h.modern.proposal(h.screen(PAGE))['status'],'Mechanism unconfirmed')

    def test_iteration_resume_and_pause(self):
        def trials(worker):
            return worker.state(True)['originals']['tesla']['iterations']['history']
        with h.closing(sqlite3.connect(self.worker.path)) as db,db:
            db.execute('UPDATE schedule SET due=9999999999')
        self.worker.tick()
        first=trials(self.worker)
        self.assertEqual(len(first),1)
        self.worker.toggle()
        resumed=h.History(self.folder)
        resumed.tick()
        self.assertEqual(trials(resumed),first)
        resumed.toggle()
        with h.closing(sqlite3.connect(self.worker.path)) as db,db:
            db.execute('UPDATE schedule SET due=9999999999')
        resumed.tick()
        self.assertEqual(trials(resumed)[0],first[0])
        self.assertEqual(trials(resumed)[1]['value'],200)

    def test_feedback_search(self):
        import iterations
        for title in ['Underwater mail','Rotating magnetic field','Kinetoscope',
                      'Blickensderfer typewriter','History of wind power','History of videotelephony',
                      'Platinum filaments']:
            report=h.modern.design(title)
            history=[]
            for _ in range(100):
                if not iterations.advance(report,history):
                    break
            else:
                self.fail('Search did not converge')
            self.assertEqual(len(history),len({(t['parameter'],t['value']) for t in history}))
            result=iterations.summary(report,history)
            self.assertEqual(result['status'],'Model candidate')
            self.assertIsNone(result['next'])
            for t in history:
                for_v=[t[k] for k in ('normal','stress','challenge')]
                passes=all(v<=report['target']+1e-10 if report['condition']=='<=' else v>=report['target']-1e-10 for v in for_v)
                self.assertEqual(t['passes'],passes)
            if title=='Underwater mail':
                self.assertFalse(history[0]['passes'])
                self.assertEqual(report['target'],10)
                self.assertAlmostEqual(result['best']['value'],.95)
                self.assertIn('GW',result['caveat'])
                self.assertGreater(iterations.pipeline(5000,.94)[2],10)
            if title=='Rotating magnetic field':
                self.assertTrue(result['best']['followup'])
                self.assertTrue(all(not x['passes'] for x in history if not x['followup']))

    def test_no_fabricated_pass(self):
        import iterations
        report=h.modern.design('Underwater mail')
        report['target']=.00001
        history=[]
        while iterations.advance(report,history):
            self.assertLess(len(history),30)
        self.assertEqual(iterations.summary(report,history)['status'],'Range exhausted')
        self.assertFalse(any(r['passes'] for r in history))
        unknown=h.modern.design('Wardenclyffe Tower')
        with h.closing(sqlite3.connect(self.worker.path)) as db:
            iterations.attach(db,unknown)
        self.assertNotIn('iterations',unknown)

    def test_evidence_search_continues_without_claiming_success(self):
        lead=dict(title='Wardenclyffe Tower',passage='Wardenclyffe',found=1,
                  simulation={'hypothesis':'Waiting for measurements'},
                  modern=h.modern.design('Wardenclyffe Tower'))
        queries=[]
        def fetch(url,**args):
            queries.append(args['query.title'])
            return {'message':{'items':[dict(title=['Wardenclyffe measurements'],DOI='10.1/record')]}}
        with h.closing(sqlite3.connect(self.worker.path)) as db,patch.object(h,'fetch',fetch):
            with db:
                db.execute('INSERT INTO pages VALUES(1,1,?,0,0)',(json.dumps(lead),))
            self.worker.research(db)
            with db:
                db.execute('UPDATE pages SET due=0')
            self.worker.research(db)
        result=self.worker.state()['leads'][0]
        self.assertEqual(result['searchRound'],2)
        self.assertNotEqual(queries[0],queries[1])
        self.assertEqual(len(result['papers']),1)
        self.assertEqual(result['modern']['status'],'Measurement needed')
        self.assertNotIn('iterations',result['modern'])

    def test_exhaustion_generates_without_promoting(self):
        import approaches,iterations
        model=h.modern.design('Kinetoscope')
        model['target']=.5
        proposal={'op':'Float the gate on a compliant mount',
                  'why':'It may absorb tension changes on reversal.',
                  'test':'Compare frame offset with a rigid mount on the same strip.'}
        with h.closing(sqlite3.connect(self.worker.path)) as db:
            for _ in range(28):
                iterations.iterate(db,{'case':model})
            original=json.loads(db.execute('SELECT history FROM iterations').fetchone()[0])
            self.assertFalse(any(t['passes'] for t in original))
            with patch.object(approaches,'ask',side_effect=[proposal,{'op':'accept'}]) as ask:
                approaches.work(db,lambda _:None)
                self.assertIn('Worst case',ask.call_args_list[0].args[0])
            iterations.attach(db,model,True)
            queue=model['exploration']
            self.assertEqual(model['iterations']['history'],original)
            self.assertAlmostEqual(queue['context']['comparison']['required']['challenge'],.21)
            self.assertEqual(queue['ideas'][0]['status'],'Untested hypothesis')
            self.assertNotIn('passes',queue['ideas'][0])
            with db:
                db.execute('UPDATE idea_queue SET due=0')
            with patch.object(approaches,'ask',return_value=proposal):
                approaches.work(db,lambda _:None)
            iterations.attach(db,model)
            self.assertEqual(model['exploration']['count'],1)
            self.assertIn('Duplicate',model['exploration']['note'])
            self.assertGreater(model['exploration']['due'],h.time.time())
            self.assertEqual(model['target'],.5)

    def test_idea_review_pause_and_retry(self):
        import approaches,iterations
        report=h.modern.design('Wardenclyffe Tower')
        idea={'op':'Compare grounded stations','why':'A control could isolate interference',
              'test':'Compare registered traces with disconnected probes'}
        with h.closing(sqlite3.connect(self.worker.path)) as db:
            iterations.iterate(db,{'test':report})
            self.worker.toggle()
            with patch.object(approaches,'ask') as ask:
                approaches.work(db,lambda _:None)
                ask.assert_not_called()
            self.worker.toggle()
            with patch.object(approaches,'ask',side_effect=[idea,{'op':'reject','reason':'Bad control'}]):
                approaches.work(db,lambda _:None)
            with db:
                db.execute('UPDATE idea_queue SET due=0')
            revised=dict(op='x-r',assumptions='Subtract the shared interference channel.')
            with patch.object(approaches,'ask',return_value=revised) as ask:
                approaches.work(db,lambda _:None)
                self.assertIn('Bad control',ask.call_args_list[0].args[0])
        h.History(self.folder)
        with h.closing(sqlite3.connect(self.worker.path)) as db:
            iterations.attach(db,report,True)
            self.assertEqual(report['exploration']['count'],1)
            self.assertEqual(report['exploration']['declined'][0]['op'],idea['op'])
            self.assertEqual(report['exploration']['ideas'][0]['simulation']['kind'],'signal')
            self.assertEqual(report['status'],'Measurement needed')
            self.assertNotIn('selected',report)
