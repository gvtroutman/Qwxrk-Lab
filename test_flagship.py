"""Cross-check browser and desktop implementations on all slider positions."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest

import flagship
import qwxrk

ROOT = Path(__file__).resolve().parent
NODE = shutil.which("node")


def example(name):
    return qwxrk.decode((ROOT / "examples" / (name + ".qwxrk")).read_bytes())


class FlagshipTests(unittest.TestCase):
    def test_replay(self):
        registry = qwxrk.builtins()
        for name in ("rain", "grid", "transit"):
            study = example(name)
            self.assertEqual(registry.process(study, True)["status"], "match")
            self.assertEqual(registry.plugins[study["plugin"]].template()["inputs"], study["inputs"])

    def test_grid(self):
        points = example("grid")["inputs"]["points"]
        self.assertTrue(flagship.grid(dict(points=points+[[4,4],[5,4],[2,5],[3,5]]))["solved"])
        self.assertEqual(flagship.grid(dict(points=[[0,0],[2,1],[4,2]]))["triples"], 1)
        self.assertEqual(flagship.grid(dict(points=[[1,y] for y in range(4)]))["triples"], 4)

    def test_invalid_inputs(self):
        for fn, inputs in [(flagship.grid,dict(points=[[0,0],[0,0]])),
                           (flagship.grid,dict(points=[[6,5]])),
                           (flagship.rain,dict(capacity=0,design=[1]*130)),
                           (flagship.rain,dict(capacity=20,design=[True]*130)),
                           (flagship.transit,dict(points=[[0,1],[1,0]],minutes=30))]:
            with self.assertRaises(ValueError):
                fn(inputs)

    @unittest.skipUnless(NODE, "Install Node.js for browser comparisons")
    def test_browser(self):
        script = """
        const {rainMap,conflicts,dip}=require('./site/app.js')
        const [rain,sky]=['rain','transit'].map(k=>JSON.parse(require('fs').readFileSync('examples/'+k+'.qwxrk')).inputs)
        console.log(JSON.stringify([
          Array.from({length:46},(_,i)=>rainMap({...rain,capacity:i+5}).score),
          Array.from({length:91},(_,i)=>dip({...sky,minutes:i+20})),
          conflicts([[0,0],[2,1],[4,2]]).count
        ]))
        """
        rain,sky,n = json.loads(subprocess.check_output([NODE,"-e",script],cwd=ROOT))
        self.assertEqual(n, 1)
        self.assertEqual(rain,[flagship.rain(dict(example("rain")["inputs"],capacity=v))["capture_basis_points"]
                               for v in range(5,51)])
        self.assertEqual(sky,[flagship.transit(dict(example("transit")["inputs"],minutes=v))
                              for v in range(20,111)])
