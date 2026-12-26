import unittest
import json
import research
import sensitivity
import experiments


class SensitivityTests(unittest.TestCase):
    def test_matches_search_and_retest(self):
        for name in research.CONTROLS:
            with self.subTest(lab=name):
                _, candidates = experiments.run(name, 0)
                a, b = candidates[:2]
                panel = sensitivity.compare(name, a, b)
                json.dumps(panel, allow_nan=False)
                for role in ('original', 'retest'):
                    row, = (r for r in panel['rows'] if r['role'] == role)
                    for key, candidate in [('A', a), ('B', b)]:
                        expected = candidate['score'] if role == 'original' else research.evaluate(
                            name, research.genome(name, candidate), True)[0]
                        self.assertAlmostEqual(row[key], expected, places=12)
                    control = research.reference(name)
                    self.assertAlmostEqual(row['control'], control['score' if role == 'original' else role])
                self.assertGreaterEqual(sum(r['role'] == 'additional' for r in panel['rows']), 3)

    def test_repeated_results_and_pair_symmetry(self):
        _, candidates = experiments.run('emergence', 1)
        a, b = candidates[:2]
        forward = sensitivity.compare('emergence', a, b)
        reverse = sensitivity.compare('emergence', b, a)
        for left, right in zip(forward['rows'], reverse['rows']):
            self.assertEqual((left['A'], left['B']), (right['B'], right['A']))
            self.assertEqual(left['control'], right['control'])

    def test_screen_reuses_pair_scores_and_deduplicates(self):
        for name in research.CONTROLS:
            with self.subTest(name=name):
                _, candidates = experiments.run(name, 0)
                a, b = candidates[:2]
                data = sensitivity.screen(name, [a], [a, b])
                self.assertEqual([c['code'] for c in data['candidates']], ['S1', 'F2'])
                pair = sensitivity.compare(name, a, b)
                for combined, direct in zip(data['panel']['rows'], pair['rows']):
                    self.assertEqual(combined['S1'], direct['A'])
                    self.assertEqual(combined['F2'], direct['B'])
                    self.assertEqual(combined['control'], direct['control'])
                json.dumps(data, allow_nan=False)

    def test_empty_screen(self):
        data = sensitivity.screen('water', [], [])
        self.assertEqual(data['candidates'], [])

    def test_reject_invalid_dimensions_and_range(self):
        for heights in ([1], [-1]*12, [10]*12):
            with self.assertRaises(ValueError):
                sensitivity.design('thermal', {'params': {'heights': heights}})


if __name__ == '__main__':
    unittest.main()
