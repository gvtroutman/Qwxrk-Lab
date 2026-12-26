from unittest import TestCase
from unittest.mock import patch

import theory_expansion as t
from test_theory_generalization import agenda


def fixture(name):
    a = agenda(name)
    a['policy']['budget'] = 544
    a['generalization'] = t.parent.build(a)
    return a


class ExpansionTests(TestCase):
    def test_replay_and_separation(self):
        for name,rule,count,cost in [('thermal','layers',12,30),('network','components',16,36)]:
            a = fixture(name)
            report = a['expansion'] = t.build(a)
            self.assertEqual(report['spent'],cost)
            exp = report['experiments'][0]
            p,r = exp['plan'],exp['result']
            self.assertEqual(t.digest(p),exp['id'])
            self.assertEqual(p['selected'],rule)
            self.assertEqual(len(p['training']),count)
            self.assertEqual(len(p['checks']),48)
            self.assertEqual(len(p['candidates']),3)
            self.assertEqual({c['size'] for c in p['cases']},{10,15,20})
            self.assertEqual(len(r['rows']),24)
            self.assertEqual(r['expandedCount'],18)
            self.assertFalse(r['priorMisses'] or r['misses'])
            self.assertGreater(r['baselineMAE'],.01)
            self.assertIn('Supported on sampled simulations',t.page(report))
            t.validate(a)
            r['rows'][0]['observed'] += .01
            with self.assertRaises(ValueError):
                t.validate(a)

    def test_no_reselection_on_failure(self):
        a = fixture('thermal')
        exp = a['generalization']['experiments'][0]
        for c,row in zip(exp['plan']['cases'],exp['result']['rows']):
            if c['probe']:
                row['observed'] = t.predict(c,'uniform')
        e = t.build(a)['experiments'][0]
        self.assertEqual(e['plan']['selected'],'uniform')
        self.assertEqual(e['result']['verdict'],'Expansion unsuccessful')
        self.assertTrue(e['result']['misses'])

    def test_eligibility_and_lineage(self):
        a = fixture('thermal')
        exp = a['generalization']['experiments'][0]
        a['policy']['budget'] = a['spent']+sum(a[k]['spent'] for k in ('validation','refinement','generalization'))+29
        with patch.object(t,'evaluate',side_effect=AssertionError):
            self.assertIn('budget',t.build(a)['deferred'][0]['reason'])
            a['policy']['budget'] += 1
            with patch.dict(a['policy'],disabled=['thermal']):
                self.assertEqual(t.build(a)['spent'],0)
            for r in exp['result']['rows']:
                r['matched'] = True
            self.assertIn('No failed',t.build(a)['deferred'][0]['reason'])
            exp['plan']['cases'][0]['setting'] += .1
            with self.assertRaises(ValueError):
                t.build(a)

    def test_extra_geometries(self):
        for v in ([0]*7,[0,6,1,5,2,4,3],[4]*7):
            self.assertAlmostEqual(t.thermal(v,.12,'layers'),t.parent.fin_score(v,.12)-.12,places=11)
        edges = [[0,3],[1,4],[2,5],[3,6]]
        for k in range(1,6):
            y = t.parent.ring_score(7,edges,1,k)-t.parent.ring_score(7,[],1,k)
            self.assertAlmostEqual(t.network(7,edges,1,k,'components'),y,places=11)
