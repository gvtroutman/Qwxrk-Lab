import unittest
from itertools import product
import numpy as np
from link_search import counts, deletions, search, BORROMEAN
from link_model import paths, build, SAMPLES, RADIUS


def brute(word, p):
    fixed = 0
    for start in product(range(p), repeat=3):
        colors = list(start)
        for letter in word:
            i = abs(letter)-1
            over = i if letter>0 else i+1
            under = 2*i+1-over
            colors[under] = (2*colors[over]-colors[under])%p
            colors[i],colors[i+1] = colors[i+1],colors[i]
        fixed += tuple(colors)==start
    return fixed


class Links(unittest.TestCase):
    def test_deletions(self):
        self.assertIsNone(deletions((1,)))
        self.assertEqual(deletions((1,1)), (0,0,2))
        for w in (BORROMEAN, search()['word']):
            self.assertEqual(deletions(w),(0,0,0))

    def test_fixed_colors(self):
        word = search()['word']
        for w in ((), BORROMEAN, word):
            for p in (3,5,13):
                self.assertEqual(brute(w,p), counts(w)[p])
        self.assertEqual([counts(w)[5] for w in ((),BORROMEAN,word)], [125,5,25])

    def test_tubes(self):
        word = search()['word']
        p = paths(word)
        self.assertEqual(len(build(p).geometry),3)
        # Bound each angular slab by disjoint radial-height rectangles.
        # Orthogonal projection onto the slab bisector scales radius by cos(pi/N).
        lo = np.minimum(p,np.roll(p,-1,axis=1))-RADIUS
        hi = np.maximum(p,np.roll(p,-1,axis=1))+RADIUS
        for i,j in ((0,1),(0,2),(1,2)):
            self.assertTrue(np.all(np.any((lo[i]>hi[j])|(lo[j]>hi[i]),axis=1)))
        recovered=[]
        for k in range(0,p.shape[1],SAMPLES):
            order = np.argsort(p[:,k,0])
            end = np.argsort(p[:,(k+SAMPLES)%p.shape[1],0])
            i,j = np.flatnonzero(order!=end)
            self.assertEqual(j,i+1)
            z = p[order,k+SAMPLES//2,1]
            recovered.append(int(i+1 if z[i]>z[j] else -i-1))
        self.assertEqual(tuple(recovered),word)
