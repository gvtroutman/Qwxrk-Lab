from link_twins import *


import unittest

class TwinChecks(unittest.TestCase):
    def test_words(self):
        # Check canonical representatives and count every rotation in each orbit.
        for n in range(2,25,2):
            words = set(necklaces(n))
            self.assertTrue(all(w==max(w[i:]+w[:i] for i in range(n)) for w in words))
            self.assertEqual(sum(len({w[i:]+w[:i] for i in range(n)}) for w in words),comb(n,n//2))

    def test_smoothing(self):
        for n in range(6,25,2):
            for w in necklaces(n):
                if deletions(w)==(0,0,0):
                    self.assertEqual(jones(w),bracket(w))

    def test_twins(self):
        result=survey()
        self.assertEqual([row[0] for row in result['survey'] if row[-1]],[24])
        self.assertEqual([x['colors'][7] for x in result['examples']],[49,343])
        pair=[tuple(1 if c=='A' else -2 for c in x['word']) for x in result['examples']]
        for k in (1,2,3,5,6,9,29):
            self.assertEqual(jones(pair[0]*k),jones(pair[1]*k))
            self.assertEqual([counts(w*k)[7] for w in pair],[49,343])
            self.assertEqual([counts(w*k)[3] for w in pair],[3,3])

if __name__=='__main__':
    unittest.main()
