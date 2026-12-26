import json
import tempfile
import unittest
from pathlib import Path
import field
import open_math as math


class OpenMath(unittest.TestCase):
    def test_cavity_reduction(self):
        witness = json.loads(Path(__file__).with_name('cavity-reduction.json').read_text())
        cells = set(map(tuple, witness['coords']))
        original = cells | {(4, 2, 0)}
        holes = math.isolated_holes(original)
        self.assertEqual(len(holes), 13)
        result = math.prune_bridges(original, holes, math.Random(0))
        self.assertEqual(result, cells)
        self.assertEqual(math.check('cavities',sorted(result))['cubes'], 55)
        job = dict(name='cavities', id=1, parent=witness['coords'])
        _, improved = math.run(job)
        self.assertLess(improved['cubes'], 55)
        self.assertGreaterEqual(improved['holes'], 13)

    def test_persistent_searches(self):
        with tempfile.TemporaryDirectory() as folder:
            field.init(Path(folder))
            try:
                with field.db:
                    field.db.execute("UPDATE settings SET enabled=name IN ('cavities','no3','heilbronn')")
                    for batch in range(2):
                        for name in math.NAMES:
                            job = field.claim('test')
                            self.assertEqual((name,batch), (job['name'],job['id']))
                            job['result'] = field.compute(job)
                            n, row = job['result']
                            if name == 'no3':
                                self.assertEqual(math.conflicts(row['coords']), row['conflicts'])
                            elif name == 'heilbronn':
                                self.assertGreater(row['score'], 0)
                            else:
                                self.assertGreaterEqual(row['holes'], 13)
                            row['score'] += 1
                            with self.assertRaises(ValueError):
                                field.finish(job)
                            row['score'] -= 1
                            self.assertTrue(field.finish(json.loads(json.dumps(job))))
                            self.assertFalse(field.finish(job))
                    field.db.execute("UPDATE settings SET enabled=0")
                field.db.close()
                field.init(Path(folder))
                self.assertFalse(field.claim('test'))
                state = field.status()
                for name in math.NAMES:
                    self.assertEqual(state[name]['jobs'], 2)
                    row = state[name]['top'][0]
                    self.assertEqual(math.check(name,row['coords'])['score'],row['score'])
            finally:
                field.db.close()
