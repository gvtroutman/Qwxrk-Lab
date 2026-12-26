import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from frontier import frontier, scan


def result(score, test):
    return dict(score=score, check=dict(retest=test))


class FrontierTests(unittest.TestCase):
    def test_ties_missing_and_dominated(self):
        rows = [result(10, 2), result(9, 4), result(8, 3), result(9, 5),
                result(7, 5), result(6, 6), result(9, 5), {'score': 11},
                result(12, None), result(float('nan'), 8)]
        data = frontier([(json.dumps(rows[:4]),), (json.dumps(rows[4:]),)])
        self.assertEqual(data, dict(jobs=2, checked=7, skipped=3,
                                    points=[rows[0], rows[3], rows[5]]))

    def test_empty_and_single(self):
        self.assertEqual(frontier([])['points'], [])
        self.assertEqual(frontier([('[{}]',)])['points'], [])
        row = result(0, 0)
        self.assertEqual(frontier([(json.dumps([row]),)])['points'], [row])

    def test_read_only_completed_lab_batches(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'experiment #1.sqlite'
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE jobs(name,id,n,results)')
            db.executemany('INSERT INTO jobs VALUES(?,?,?,?)', [
                ('water', 1, 32, json.dumps([result(3, 4)])),
                ('water', 0, None, None),
                ('thermal', 2, 32, json.dumps([result(4, 5)]))])
            db.commit()
            db.close()
            before = path.read_bytes()
            self.assertEqual(scan(path, 'water')['points'], [result(3, 4)])
            self.assertEqual(path.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
