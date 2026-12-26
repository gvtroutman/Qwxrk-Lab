"""Numerical benchmark coverage, fault injection and maturity gating."""
import unittest
from unittest.mock import patch

import numpy as np

import experiments
import reference_solvers as ref
import replicate
import research
import solver_bench as bench
import studies


class SolverTests(unittest.TestCase):
    def test_known_answers_and_controls(self):
        self.assertEqual({f[0] for f in bench.fixtures()},set(replicate.METHODS))
        for name in replicate.METHODS:
            with self.subTest(module=name):
                result=bench.run(name,dict(cases=[]))
                self.assertTrue(result['passed'],[r for r in result['rows'] if not r['passed']])

    def test_sparse_solvers(self):
        for heights in ([0]*12,[9]*12,[0,1]*6,list(range(10))+[2,1]):
            for h in (.02,.08,.12):
                self.assertAlmostEqual(ref.fin(heights,h),replicate.thermal(
                    ref.decode('thermal',heights),h),places=9)
        for site in (None,0,1,2,3):
            for bits in ([0]*18,[1]*18,[1,0]*9):
                row=ref.decode('lattice',bits)
                self.assertAlmostEqual(ref.truss(row['view'],site),replicate.lattice(row,site),places=10)

    def test_nonfinite_and_shape_mismatch(self):
        for value in (np.nan,np.inf,[1.]):
            self.assertFalse(bench.compare('invalid',1.,{'solver':lambda:value})['passed'])

    def test_fault_in_changed_condition_blocks_verification(self):
        case=experiments.run('thermal',1)[1][0]
        research.check('thermal',case)
        study=dict(cases=[case])
        result=dict(checks=[replicate.check('thermal',case)],hypothesis=None)
        self.assertTrue(result['checks'][0]['agrees'])
        original=ref.fin
        def faulty(heights,h):
            return original(heights,h)+float(h==.04)
        with patch.object(ref,'fin',faulty):
            b=bench.run('thermal',study)
        self.assertEqual(b['failed'],2)
        review=studies.review('thermal',study,result,{},b)
        self.assertEqual(review['maturity'],3)
        self.assertFalse(review['evidence']['Independent numerical verification'])

    def test_corrupted_draw_is_identified(self):
        data=dict(cases=[],designs=[[0]*12],followup=[[[0.,.081]]])
        b=bench.run('thermal',data)
        self.assertEqual(b['failed'],1)
        self.assertEqual(b['rows'][-1]['label'],'draw 1')
        self.assertFalse(b['rows'][-1]['passed'])


if __name__=='__main__':
    unittest.main()
