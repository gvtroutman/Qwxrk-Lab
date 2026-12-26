import copy
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import blind_challenges as b
import challenge_targets as targets


class Challenges(unittest.TestCase):
    def test_archive_labels_are_hidden(self):
        study=dict(features=['x'],target='count',groups=[[[i,i+1],[i+.1,i+2]] for i in range(15)])
        plan=b.prepare('galaxy',study,123)
        changed=copy.deepcopy(study)
        for group in changed['groups'][plan['cut']:]:
            for row in group:
                row[-1]+=9999
        self.assertEqual(plan,b.prepare('galaxy',changed,123))
        self.assertNotEqual(b.score(plan,study)['metrics'],b.score(plan,changed)['metrics'])

    def test_lock_and_disjoint(self):
        study=dict(features=b.learning.FEATURES['water'],target='fraction',cases=[])
        inputs=dict(studies=dict(water=study))
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            original=b.score
            def check(plan,study):
                with sqlite3.connect(folder/'challenges.sqlite') as db:
                    raw,commit,answer=db.execute('SELECT plan,commitment,result FROM challenges').fetchone()
                self.assertEqual(json.loads(raw),plan)
                self.assertEqual(commit,b.digest(plan))
                self.assertIsNone(answer)
                return original(plan,study)
            with patch.object(b,'score',side_effect=check) as score:
                archive=b.run(folder,inputs)
                self.assertEqual(archive,b.run(folder,inputs))
                self.assertEqual(score.call_count,1)
            run=archive['runs']['water']
            plan=run['plan']
            self.assertEqual(len(set(map(tuple,plan['trainDesigns']+plan['designs']))),b.TRAIN+b.TEST)
            for pools in plan['picks'].values():
                self.assertEqual(len(pools),b.TEST//b.POOL)
                for i,pool in enumerate(pools):
                    self.assertEqual(len(set(pool)),b.BUDGET)
                    self.assertTrue(all(j//b.POOL==i for j in pool))
            self.assertEqual(b.replay(inputs,archive),1)
            plan['predictions']['model'][0]+=1
            with self.assertRaises(ValueError):
                b.replay(inputs,archive)

    def test_recovery(self):
        plan=targets.prepare('shape',{},7)
        self.assertEqual(targets.score('shape',{},plan)['exact'],32)
        tess=dict(cases=[dict(period=4,title='test',known=[dict(pl_orbper=2,pl_name='one')]),
                         dict(period=3,known=[])])
        frozen=targets.prepare('tess',tess,7)
        result=targets.score('tess',tess,frozen)
        self.assertEqual(result['unscored'],1)
        self.assertFalse(result['rows'][0]['matched'])
        tess['cases'][0]['known'][0]['pl_orbper']=4
        self.assertEqual(frozen,targets.prepare('tess',tess,7))

    def test_missed_faults(self):
        row=dict(expected=.5,featureCount=1,responseCount=2)
        with patch.object(b.replicate,'check',return_value=dict(agrees=True)):
            self.assertEqual(b.faults('galaxy',dict(cases=[row]),1)['missed'],1)
        self.assertEqual(row['expected'],.5)


if __name__=='__main__':unittest.main()
