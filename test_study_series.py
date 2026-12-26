from pathlib import Path
import unittest

import qwxrk
import study_series


class StudyTests(unittest.TestCase):
    def test_replay_and_input_integrity(self):
        registry = qwxrk.builtins()
        for name in study_series.SPECS:
            path = Path(__file__).parent/"examples"/(name+".qwxrk")
            project = qwxrk.decode(path.read_bytes())
            self.assertEqual(registry.process(project,True)["status"], "match")
            project["inputs"]["unregistered"] = True
            with self.assertRaises(ValueError):
                registry.process(project,True)

    def test_water_matches_original_model(self):
        import flagship
        data = study_series.inputs("catchment")
        result = study_series.water(data)
        self.assertEqual(result["candidates"],210)
        self.assertEqual(result["inward_rows_from_top"],[1,2,3,10])
        for i,capacity in enumerate((40,20,10)):
            control = flagship.rain(dict(data,capacity=capacity))
            self.assertAlmostEqual(result["capture_pct"]["original"][i],
                                   control["capture_basis_points"]/100,delta=.0051)

    def test_followup(self):
        result = study_series.sky(study_series.inputs("sector"))
        self.assertEqual(result["4"]["predicted"]["median_ppm"],322.7)
        self.assertEqual(result["4"]["control"]["median_ppm"],.5)
        self.assertEqual(result["4"]["predicted"]["positive"],3)
        self.assertEqual(result["4"]["predicted"]["sap_median_ppm"],295)
        self.assertEqual(result["4"]["predicted"]["sap_range_ppm"],[250.5,3170.4])

    def test_thermal_reversal(self):
        result = study_series.cooling(study_series.inputs("ribs"))
        for h,row in result.items():
            self.assertEqual(row["layouts"],924)
            self.assertEqual(row["ties"],7)
            self.assertEqual(row["finned"],row["best"])
            self.assertEqual(row["gain_pct"]>0,float(h)<1/6)
