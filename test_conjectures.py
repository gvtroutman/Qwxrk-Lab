import unittest

from check_geometry import scan, verify
from conjectures import experiment, measure


class VoxelTests(unittest.TestCase):
    def test_gap(self):
        cells = ((0,0,0), (0,1,0), (1,1,0), (2,0,0), (2,1,0))
        self.assertEqual(scan(cells), measure(cells))
        self.assertEqual(scan(cells)['gaps'], 1)

    def test_disconnected(self):
        with self.assertRaises(ValueError):
            scan(((0,0,0), (1,1,0)))

    def test_search(self):
        report = experiment()
        self.assertEqual(report['training_count'], 639)
        self.assertEqual(report['total'], 27622)
        result = next(r for r in report['results'] if r['rule'] ==
                      dict(inputs=('volume', 'views'), determines='area'))
        x, y = [scan(e['cells']) for e in result['evidence']]
        self.assertEqual(x['views'], y['views'])
        self.assertEqual((x['volume'], y['volume']), (7, 7))
        self.assertEqual({x['area'], y['area']}, {28, 30})

    def test_false_witness(self):
        report = experiment(3, 4)
        report['results'] = [dict(rule=dict(area_coefficients=(2, 2)),
                                  status='refuted', evidence=[dict(cells=((0,0,0),))])]
        with self.assertRaises(ValueError):
            verify(report)
