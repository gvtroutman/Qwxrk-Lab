import json
import tempfile
import unittest
from pathlib import Path

import field as f
import missions as ms
import numpy as np


class Targets(unittest.TestCase):
    def test_draws(self):
        for name in ms.QUESTIONS:
            if name=='shape':continue
            job=dict(name=name,id=2)
            result=ms.compute(job)
            self.assertEqual(result,ms.compute(job))
            json.dumps(result,allow_nan=False)
            row=result[1]
            if name=='thermal':self.assertEqual(sum(row['genome']),sum(row['reference']))
            if name=='network':self.assertLessEqual(sum(row['genome']),8)
            if name=='acoustic':self.assertLess(max(np.add(row['genome'][4:8],row['genome'][8:])),80)

    def test_copies(self):
        s=np.array([[1,1],[1,0]])
        grid=np.zeros((9,9),int)
        grid[:2,:2]=grid[6:8,6:8]=s
        self.assertEqual(ms.copies(grid,s),2)
        grid[4,4]=1
        self.assertEqual(ms.copies(grid,s),0)

    def test_resume_and_lease(self):
        with tempfile.TemporaryDirectory() as root:
            f.init(Path(root),True)
            with f.db:
                job=ms.claim(f.db,'water')
                self.assertFalse(ms.claim(f.db,'water'))
                f.db.execute('UPDATE campaign SET expiry=0')
                retry=ms.claim(f.db,'water')
                self.assertFalse(f.finish(job))
                retry['result']=f.compute(retry)
                self.assertTrue(f.finish(retry))
                self.assertFalse(f.finish(retry))
            f.db.close()
            f.init(Path(root))
            self.assertEqual(f.status()['water']['mission']['tested'],24)
            self.assertEqual(f.status()['water']['jobs'],0)
            f.db.close()
