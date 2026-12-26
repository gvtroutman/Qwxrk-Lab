import json
from pathlib import Path
import tempfile
import unittest

import dataset_import
import experiment_library
import qwxrk
import qwxrk_dev


class DeveloperTests(unittest.TestCase):
    def test_generated_disciplines(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in qwxrk_dev.STARTERS:
                with self.subTest(name=name):
                    target = Path(folder)/("demo-"+name)
                    qwxrk_dev.create(target, name)
                    fixture = qwxrk_dev.check(target)
                    registry = qwxrk.builtins()
                    registry.load([target/"plugin.py"])
                    replay = registry.process(qwxrk.decode(qwxrk.encode(fixture)), True)
                    self.assertEqual(replay["status"], "match")
                    self.assertEqual(fixture["plugin"], target.name+"@1")

    def test_physical_units_and_boundaries(self):
        from examples.eclipse import depth
        from examples.runoff import volume
        self.assertEqual(depth(dict(baseline=2000000, minimum=1999999)), {"depth_ppm": 1})
        self.assertEqual(depth(dict(baseline=10, minimum=10)), {"depth_ppm": 0})
        self.assertEqual(volume(dict(area_cm2=1, rain_mm=1)), {"volume_ml": 0.1})
        self.assertEqual(volume(dict(area_cm2=1, rain_mm=0)), {"volume_ml": 0.0})

    def test_starter_contract(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)/"range-demo"
            qwxrk_dev.create(target)
            self.assertEqual(qwxrk_dev.check(target)["expected"],dict(range=3,count=3))
            with self.assertRaises(FileExistsError):
                qwxrk_dev.create(target)
            cases = target/"cases.json"
            original = json.loads(cases.read_bytes())
            for change in (dict(expected={"range":4}),dict(invalid=[{"values":[1,2]}]),
                           dict(plugin="other@1"),dict(invalid=[])):
                cases.write_bytes(qwxrk.encode(original | change))
                with self.assertRaises(ValueError):
                    qwxrk_dev.check(target)

    def test_unique_replayable_library(self):
        registry = qwxrk.builtins()
        items = list(experiment_library.catalog())
        self.assertGreaterEqual(len(items),20)
        self.assertEqual(len({item["path"] for item in items}),len(items))
        for item in items:
            with self.subTest(path=item["path"]):
                self.assertEqual(registry.process(qwxrk.decode(item["file"]),True)["status"],"match")

    def test_export_roundtrip(self):
        data = {"pairs":[["North, east","01",-2.5,3.0]]}
        for fmt in ("csv","json"):
            raw = dataset_import.export_pairs(data,fmt)
            self.assertEqual(dataset_import.parse(dict(format=fmt,text=raw)),data)
        data["pairs"][0][0]="=1+1"
        with self.assertRaises(ValueError):
            dataset_import.export_pairs(data)
        self.assertTrue(dataset_import.export_pairs(data,"json"))

    def test_notebook_is_clean(self):
        book = json.loads(Path(__file__).with_name("first_study.ipynb").read_bytes())
        for cell in book["cells"]:
            if cell["cell_type"]=="code":
                self.assertFalse(cell["outputs"])
                compile("".join(cell["source"]),"first_study.ipynb","exec")
