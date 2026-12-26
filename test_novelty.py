import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import json

import novelty


class NoveltyTests(unittest.TestCase):
    def setUp(self):
        self.model = dict(numerator=[[1/12,[1,0]],[-.5,[0,1,1]]],
                          denominator=[[1/12,[0]],[3,[1]],[.25,[0,1]]])
        leader = dict(equation='thermal expression', model=self.model)
        plan = dict(kind='equation', labels=['n','h'], scope='isolated', search=dict(leaders=[leader]))
        self.job = dict(name='thermal', plan=plan, id='job', result=dict(verdict='Matches within tolerance'))
        search = dict(axis=1, order=2, branches=[dict(region='all',sign=-1,claim='curve')])
        module = dict(variables=plan['labels'], searches=[search])
        self.agenda = dict(jobs=[self.job],equationProofs=dict(modules=dict(thermal=dict(status='checked',scope='model'))),
                           theoremSearch=dict(modules=dict(thermal=module),results=dict(curve=dict(status='checked'))))
        self.refs = dict(papers=[], searches=[dict(source='Crossref',status='failed',count=0)])
        self.studies = dict(thermal=dict(refs=self.refs,review=dict(classification='Improvement')))

    def build(self, **kwargs):
        return novelty.build(self.agenda,self.studies,**kwargs)

    def test_algebra(self):
        self.assertIn('12 + n',novelty.family(self.model,['n','h'])['reason'])
        self.model['denominator'][-1][0] = .2500000001
        self.assertIsNone(novelty.family(self.model,['n','h']))
        self.model['denominator'][-1][0] = .5
        self.assertIsNone(novelty.family(self.model,['n','h']))
        line = dict(numerator=[[-.01,[1]],[2,[]]],denominator=[])
        self.assertEqual(novelty.family(line,['S','L'])['axis'],1)
        line['numerator'].append([1,[1,1]])
        self.assertIsNone(novelty.family(line,['S','L']))

    def test_axis_and_missing_evidence(self):
        result = self.build()
        curve, equation = result['items']
        self.assertIsNone(curve['family'])
        self.assertTrue(equation['family'])
        self.assertTrue(all(r['classification']=='Unresolved' for r in result['items']))
        self.assertIn('Crossref failed',novelty.panel(result))
        self.job['result']['verdict'] = 'No predictive improvement'
        self.assertEqual(self.build()['items'][0]['priority'],4)

    def test_metadata(self):
        self.refs['papers'] = [dict(title='<script> heat sink fins',url='https://example.org/a')]*2 + [
            dict(title='surface conductance fins',url='javascript:bad')]
        result = self.build()
        self.assertEqual(len(result['items'][0]['leads']),1)
        self.assertNotIn('<script>',novelty.page(result))

    def test_bound_review(self):
        key = self.build()['items'][0]['id']
        review = dict(id=key,classification='Potentially original',reviewer='Tester',reason='Comparison',
                      links=['https://example.org/study'])
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder/'literature'/'claim-reviews'
            path.mkdir(parents=True)
            (path/(key+'.json')).write_text(json.dumps(review))
            report = self.agenda['novelty'] = self.build(folder=folder)
            self.assertEqual(report['items'][0]['priority'],0)
            novelty.validate(self.agenda,self.studies)
            report['items'][0]['priority'] = 4
            with self.assertRaises(ValueError):
                novelty.validate(self.agenda,self.studies)
            self.refs['searches'][0]['status'] = 'empty'
            self.assertIsNone(self.build(folder=folder)['items'][0]['review'])
        review['links'] = ['javascript:bad']
        with self.assertRaises(ValueError):
            novelty.check_review(review,key)
