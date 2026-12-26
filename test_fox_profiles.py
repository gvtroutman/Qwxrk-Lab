from math import comb, gcd
import json
from pathlib import Path
import unittest
from fox_profiles import census, matrix, profile
from link_search import propagate, deletions
from link_twins import fixed, necklaces, jones, bracket

report = json.loads(Path(__file__).with_name('fox_profiles.json').read_text())
def words(i):
    return [tuple(1 if c=='A' else -2 for c in e['word']) for e in report['hits'][i]]

class Profiles(unittest.TestCase):
    def test_census(self):
        self.assertEqual(json.loads(json.dumps(census())),report)
        self.assertEqual([r[-1] for r in report['rows']], [0]*10+[1,4])
        for n in range(2,25,2):
            seen = set()
            size = 0
            for w in necklaces(n):
                rotations = {w[i:]+w[:i] for i in range(n)}
                key = min(rotations)
                self.assertNotIn(key,seen)
                seen.add(key)
                size += len(rotations)
            self.assertEqual(size,comb(n,n//2))

    def test_powers(self):
        for i in range(len(report['hits'])):
            u,v = words(i)
            self.assertEqual(jones(u),bracket(v))
            for w in (u,v):
                self.assertEqual(deletions(w),(0,0,0))
                t,g,h = profile(w)
                prev,s = 0,1
                for k in range(1,33):
                    for r,expected in [(2*k-1,g*(s+prev)),(2*k,h*s)]:
                        a,b,c,d = matrix(w*r)
                        self.assertEqual(gcd(a-1,b,c,d-1),expected)
                        for triple,col in [((1,0,0),(a,c)),((1,1,0),(b,d))]:
                            x,y,z = propagate(w*r,triple)
                            self.assertEqual((x-y,y-z),col)
                    prev,s = s,t*s-prev

    def test_direct_counts(self):
        self.assertEqual([fixed(w*2,9) for w in words(0)],[243,729])
        self.assertEqual([fixed(w,7) for w in words(-1)],[49,343])
        for w in words(0):
            for r in range(1,5):
                t,g,_ = profile(w*r)
                for m in range(2,11):
                    self.assertEqual(fixed(w*r,m),m*gcd(m,g)*gcd(m,(t-2)//g))
