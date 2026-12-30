import tempfile
import unittest
from pathlib import Path

import field as f
import full_shapes as full
import screening as sc


class FullSearch(unittest.TestCase):
    def test_modes(self):
        self.assertEqual({sc.category(sc.start(i)) for i in range(29)}, set(sc.CATEGORIES))
        self.assertEqual(len({sc.start(i)+b for i in range(290) for b in range(3)}), 870)
        self.assertEqual(len(sc.bank()[0]), 1402)
        self.assertEqual(len(sc.bank()[1]['pool']), 70)
        self.assertFalse(sc.valid_model(sc.start(0), 2240))
        self.assertTrue(sc.valid_model(sc.start(0)+2, 2239))

    def test_worker(self):
        with tempfile.TemporaryDirectory() as folder:
            f.init(Path(folder))
            try:
                f.db.execute("UPDATE settings SET enabled=(name='shape')")
                a=f.claim('A',True)
                self.assertTrue(a['full_shape'])
                self.assertTrue(full.renew(f.db,f.workers,dict(a,worker='A',step=27)))
                f.db.execute("UPDATE jobs SET until=0 WHERE name='shape'")
                b=f.claim('B',True)
                self.assertFalse(f.finish(a))
                self.assertFalse(full.renew(f.db,f.workers,dict(a,worker='A',step=27)))
                self.assertNotIn('full_shape', f.claim('C',True))
                b['result']=full.evaluate(0)
                self.assertTrue(f.finish(b))
                self.assertFalse(f.finish(b))
                state=full.dashboard(f.db,f.workers,f.errors)['shape']
                self.assertEqual(state['n'],6720)
                row=state['top'][0]
                self.assertEqual(row['hits'],100)
                self.assertTrue(sc.repeat(row,row))
                self.assertTrue(f.m.preview(row['seed'],row['index']).startswith(b'\x89PNG'))
                recipe=dict(row,params=f.m.geo.parameters(row['seed'],row['index']),hits=96)
                self.assertFalse(sc.screen(recipe,1.)['pick'])
                f.db.commit()
            finally:
                f.db.close()
