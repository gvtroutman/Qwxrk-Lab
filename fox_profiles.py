"""Exact Fox profiles for all moduli and all powers of Field Lab three-braids."""
from collections import defaultdict
from math import gcd, comb
from pathlib import Path
import json
from link_twins import necklaces, jones, bracket
from link_search import deletions


def matrix(w):
    a,b,c,d = 1,0,0,1
    for letter in w:
        if letter == 1:
            c,d = a+c,b+d
        elif letter == -2:
            a,b = a+c,b+d
        else:
            raise ValueError(letter)
    return a,b,c,d


def profile(w):
    a,b,c,d = matrix(w)
    assert a*d-b*c == 1
    return a+d, gcd(a-1,b,c,d-1), gcd(a-d,2*b,2*c)


def census():
    rows, hits = [], []
    for n in range(2,25,2):
        groups = defaultdict(dict)
        total = passed = orbit = 0
        for w in necklaces(n):
            total += 1
            rotations = {w[i:]+w[:i] for i in range(n)}
            orbit += len(rotations)
            if deletions(w) != (0,0,0):
                continue
            passed += 1
            p = jones(w)
            assert p == bracket(w) and p[-1][0]-p[0][0] == n
            groups[p].setdefault(profile(w), ''.join('A' if i==1 else 'B' for i in w))
        assert orbit == comb(n,n//2)
        mixed = [g for g in groups.values() if len(g)>1]
        rows.append([n,total,passed,len(groups),len(mixed)])
        hits.extend([dict(word=w,profile=k) for k,w in sorted(g.items())] for g in mixed)
    return dict(columns=['length','cyclic_words','passed','polynomials','mixed_profiles'],
                rows=rows,hits=hits)


if __name__ == '__main__':
    result = census()
    print(result)
    Path(__file__).with_name('fox_profiles.json').write_text(json.dumps(result,indent=2))
