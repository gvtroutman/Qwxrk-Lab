"""Exact finite search for Brunnian 3-braids with equal Jones and unequal Fox-7 counts."""
from collections import Counter, defaultdict
from itertools import product
from math import comb, gcd
from pathlib import Path
import json
from link_search import deletions, propagate, counts


def necklaces(n):
    """Balanced binary necklaces, including periodic words, by prefix recursion."""
    a = [0]*(n+1)
    def rec(i, period, ones):
        if ones > n//2 or i-1-ones > n//2:
            return
        if i > n:
            if n % period == 0:
                yield tuple(1 if x == 0 else -2 for x in a[1:])
            return
        a[i] = a[i-period]
        yield from rec(i+1, period, ones+a[i])
        if not a[i-period]:
            a[i] = 1
            yield from rec(i+1, i, ones+1)
    yield from rec(1, 1, 0)


def jones(w):
    """Reduced Burau trace at t=-X with carry-free base X. Writhe zero."""
    n = len(w)
    assert set(w) <= {1,-2} and 2*w.count(1)==n
    x = 1 << (n+2)
    a,b,c,d = 1,0,0,1
    for letter in w:
        if letter == 1:
            a,b,c,d = a*x,a+b,c*x,c+d
        else:
            a,c = x*(a+b),x*(c+d)
    value = a+d
    poly = Counter({1:1,-1:1})
    for i in range(n+1):
        value, digit = divmod(value,x)
        e = i-n//2
        poly[e] += digit if e%2==0 else -digit
    assert not value
    return tuple(sorted((e,v) for e,v in poly.items() if v))


def bracket(w):
    """Independent smoothing sum, merging states with identical boundary pairings."""
    start = (3,4,5,0,1,2)
    states = {(start,0):1}
    for letter in w:
        i = 3+abs(letter)-1
        sign = 1 if letter>0 else -1
        nxt = Counter()
        for (p,e),v in states.items():
            nxt[p,e+sign] += v
            if p[i]==i+1:
                for k in (-2,2):
                    nxt[p,e-sign+k] -= v
            else:
                q = list(p)
                a,b = p[i:i+2]
                q[a],q[b],q[i],q[i+1] = b,a,i+1,i
                nxt[tuple(q),e-sign] += v
        states = nxt
    out = Counter()
    for (p,e),v in states.items():
        unseen = set(range(6))
        loops = 0
        while unseen:
            loops += 1
            i = next(iter(unseen))
            while i in unseen:
                unseen.remove(i)
                unseen.remove(p[i])
                i = start[p[i]]
        k = loops-1
        for j in range(k+1):
            power = e+2*k-4*j
            assert power%4==0
            out[-power//4] += v*(-1)**k*comb(k,j)
    return tuple(sorted((e,v) for e,v in out.items() if v))


def fixed(w,p):
    total = 0
    for colors in product(range(p),repeat=3):
        c = list(colors)
        for x in w:
            i = abs(x)-1
            over = i if x>0 else i+1
            under = 2*i+1-over
            c[under] = (2*c[over]-c[under])%p
            c[i],c[i+1] = c[i+1],c[i]
        total += tuple(c)==colors
    return total


def survey():
    rows = []
    hits = []
    for n in range(2,25,2):
        seen = defaultdict(dict)
        total = valid = 0
        for w in necklaces(n):
            total += 1
            if deletions(w)!=(0,0,0):
                continue
            valid += 1
            poly = jones(w)
            assert poly[-1][0]-poly[0][0]==n
            seen[poly].setdefault(counts(w)[7],w)
        assert total*n==sum(comb(gcd(n,i),gcd(n,i)//2) for i in range(n) if gcd(n,i)%2==0)
        pairs = [group for group in seen.values() if len(group)>1]
        rows.append([n,total,valid,len(seen),len(pairs)])
        hits.extend(pairs)
    group = hits[0]
    words = [group[c] for c in sorted(group)]
    poly = jones(words[0])
    records = []
    for w in words:
        assert jones(w)==bracket(w)==poly
        colors = {p:fixed(w,p) for p in (3,7)}
        assert colors[3]==3 and colors[7]==counts(w)[7]
        for p,k in ((3,4),(7,7)):
            for v in ((1,0,0),(0,1,0),(0,0,1)):
                assert tuple(x%p for x in propagate(k*w,v))==v
        records.append(dict(word=''.join('A' if x==1 else 'B' for x in w),
                            colors=colors,deleted=deletions(w)))
    return dict(columns=['length','necklaces','passed_deletions','polynomials','mixed_Fox7_groups'],
                survey=rows,examples=records,jones=dict(poly))


if __name__=='__main__':
    report = survey()
    print(report)
    Path('twins.json').write_text(json.dumps(report,indent=2))
