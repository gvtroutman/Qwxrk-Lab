import importlib.util
import unittest
from unittest.mock import patch

import advanced_solvers as a
import research


class ExternalChecks(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec('gmsh') and importlib.util.find_spec('skfem'),'Install requirements-solvers.txt')
    def test_slab_and_mesh(self):
        files={}
        data=a.run_heat(dict(cases=[]),files)
        self.assertEqual(data['status'],'passed')
        for r in data['rows'][0]['settings']:
            self.assertAlmostEqual(r['score'],r['h']/(1+r['h']),places=10)
            self.assertEqual(len(r['levels']),4)
            self.assertLess(r['levels'][-1]['balanceError'],1e-9)
            self.assertIn('SCALARS temperature',files[f"heat/section0-{r['h']}.vtk"])

    @unittest.skipUnless(a.ccx_path(),'CalculiX required')
    def test_ccx_load_cases(self):
        files={}
        data=a.run_structure(dict(cases=[]),files)
        self.assertEqual(data['status'],'passed')
        self.assertEqual(len(files),8)
        for i,row in enumerate(data['rows'][0]['settings']):
            primary=research.evaluate('lattice',[1]*18,bool(i))
            for actual,expected in zip(row['compliance'],primary[1]['compliance']):
                self.assertAlmostEqual(actual,expected,delta=.000051)
        original=a.compliance
        def faulty(text,site,axis):
            return original(text,site,axis)+(.01 if axis==2 else 0)
        with patch.object(a,'compliance',side_effect=faulty):
            bad=a.run_structure(dict(cases=[]),{})
            self.assertLess(bad['maxRelativeError'],1e-6)
            self.assertEqual(bad['status'],'review')

    def test_missing_and_malformed(self):
        with patch.object(a,'ccx_path',return_value=None):
            self.assertEqual(a.run_structure(dict(cases=[]),{})['status'],'unavailable')
        with self.assertRaises(ValueError):
            a.truss_deck([(0,16)],'TOP',1)
        with self.assertRaises(ValueError):
            a.compliance('13 2.0 1.0 0.0','TOP',1)
        with patch.object(a,'run_heat',side_effect=ArithmeticError('balance')):
            result,_=a.run({'studies':{'thermal':{}}},{'runs':{}})
            self.assertEqual(result['thermal']['status'],'failed')

    def test_leave_one_out(self):
        studies=dict(tess=dict(cases=[dict(title='trial',depths=[100,100,100],rawDepths=[100,180,180])]))
        rows=a.investigate(studies,dict(runs={}))['tess']
        self.assertEqual(rows[0]['omissionsClearingFlag'],2)


if __name__=='__main__': unittest.main()
