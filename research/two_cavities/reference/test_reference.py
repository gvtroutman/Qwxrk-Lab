import unittest
from qwxrk_topology import analyze, benchmark, fixtures, records


class ReferenceTests(unittest.TestCase):
    def test_detector(self):
        self.assertEqual(benchmark(lambda s: analyze(s)["cavities"]),
                         dict(tested=115, passed=115, failed=[]))
        self.assertIn("G001", benchmark(lambda s: [])["failed"])

    def test_transformed_witnesses(self):
        bins = {(r["geometry_id"],r["cells"],r["order_full"],r["order_proper"])
                for r in records("symmetry")}
        for case in fixtures():
            if case["case"].startswith("G") and "-" not in case["case"]:
                r = analyze([(z+9,y-4,x) for x,y,z in case["solid"]])
                self.assertEqual(r["geometry_id"], case["case"])
                self.assertIn((case["case"],r["cells"],r["order_full"],r["order_proper"]),bins)

    def test_invalid(self):
        for cells in [[],[(0,0,0)]*2,[(0,0,0),(1,1,0)],[(0,0,0.5)],[(1,2)]]:
            with self.assertRaises(ValueError):
                analyze(cells)
        with self.assertRaises(ValueError):
            list(records("geometry", bogus=1))

    def test_cube(self):
        r = analyze([(0,0,0)])
        self.assertEqual((r["order_full"],r["order_proper"],r["achiral"]),(48,24,True))
        self.assertIsNone(r["geometry_id"])

    def test_tables(self):
        self.assertEqual(len(list(records("geometry"))),57)
        for row in records(volumes="all"):
            entries = list(records("layouts", cells=row["cells"], cavities=row["cavities"]))
            self.assertEqual(len(entries),row["layouts"])
            for field in ("fixed","one_sided","free","achiral_free","chiral_pairs"):
                self.assertEqual(sum(r[field] for r in entries),row[field])
        seq = next(records("sequences", cavities=2, volumes="all", convention="fixed"))
        self.assertEqual(seq["terms"][-1],3492552810544)
