import json
import tempfile
import unittest
from pathlib import Path

import field
import voxel_lab


class ContinuousSearch(unittest.TestCase):
    def test_queue(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            field.init(path)
            try:
                with field.db:
                    field.db.execute("UPDATE settings SET enabled=(name='conjecture')")
                    first = field.claim('first')
                    self.assertFalse(field.claim('second'))
                    field.db.execute("UPDATE jobs SET until=0")
                    retry = field.claim('second')
                    self.assertFalse(field.finish(first))
                    retry['result'] = field.compute(retry)
                    self.assertTrue(field.finish(json.loads(json.dumps(retry))))
                    self.assertFalse(field.finish(retry))
                    field.db.execute("UPDATE settings SET enabled=0")
                field.db.close()
                field.init(path)
                self.assertFalse(field.claim('paused'))
                with field.db:
                    field.db.execute("UPDATE settings SET enabled=1 WHERE name='conjecture'")
                    for batch in range(1, 4):
                        job = field.claim('worker')
                        self.assertEqual(job['id'], batch)
                        job['result'] = field.compute(job)
                        self.assertLess(len(json.dumps(job)), 100000)
                        self.assertTrue(field.finish(json.loads(json.dumps(job))))
                state = field.status()['conjecture']
                self.assertEqual(state['n'], 27622 + 3*voxel_lab.BATCH)
                self.assertEqual(sum(r.get('refuted')==0 for r in state['rules']), 9)
                field.formal.register(field.db,'identity','shape','Identity','Voxel search',0,'Formally proven')
                linked = field.status()['conjecture']['rules']
                self.assertEqual([r['rule'] for r in linked if r['status']=='Formally proven'],
                                 [{'area_coefficients':[2,2]}])
                self.assertEqual(sum(r['status']=='Disproven' for r in linked),9)
                for rule in state['rules']:
                    for batch in (rule['first'], rule.get('refuted', 0)):
                        saved = field.db.execute("SELECT results FROM jobs WHERE name='conjecture' AND id=?", (batch,)).fetchone()[0]
                        self.assertIn('results', json.loads(saved))
            finally:
                field.db.close()

    def test_replay(self):
        self.assertEqual(voxel_lab.run(2), voxel_lab.run(2))
        self.assertNotEqual(next(voxel_lab.samples(1)), next(voxel_lab.samples(2)))
