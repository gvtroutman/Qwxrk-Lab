"""Search closed alternating three-strand braids for Brunnian links."""
from itertools import product
from collections import Counter
import json
from pathlib import Path

BORROMEAN = (1, -2) * 3
MODULI = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31)


def deletions(word):
    """Return two-strand exponents after each deletion, or None for a nonpure braid."""
    labels = [0, 1, 2]
    sums = [0, 0, 0]
    for letter in word:
        if letter not in (1, -1, 2, -2):
            raise ValueError(letter)
        i = abs(letter) - 1
        sums[labels[2 if i == 0 else 0]] += 1 if letter > 0 else -1
        labels[i], labels[i+1] = labels[i+1], labels[i]
    return tuple(sums) if labels == [0, 1, 2] else None


def propagate(word, colors):
    a = list(colors)
    for letter in word:
        i = abs(letter) - 1
        x, y = a[i:i+2]
        a[i:i+2] = (2*x-y, x) if letter > 0 else (y, 2*y-x)
    return a


def counts(word):
    # Translation symmetry fixes the third input color to zero. Count the
    # kernel of the remaining two columns of the closure equations over F_p.
    a, b = propagate(word, (1,0,0)), propagate(word, (0,1,0))
    a[0] -= 1
    b[1] -= 1
    minors = [a[i]*b[j]-a[j]*b[i] for i,j in ((0,1),(0,2),(1,2))]
    return {p: p if any(x%p for x in minors) else
            p*p if any(x%p for x in a+b) else p**3 for p in MODULI}


def search(limit=16):
    control = counts(BORROMEAN)
    seen = Counter()
    candidates = []
    for n in range(6, limit+1, 2):
        for mid in product((1,-2), repeat=n-2):
            if mid.count(1) != n//2-1:
                continue
            w = (1, *mid, -2)
            if w != max(w[i:]+w[:i] for i in range(n)):
                continue
            seen['cyclic_words'] += 1
            if deletions(w) != (0,0,0):
                continue
            seen['trivial_deletions'] += 1
            c = counts(w)
            if c == control or all(c[p] == p**3 for p in c):
                continue
            seen['distinguished'] += 1
            if any(w == w[:i]*(n//i) for i in range(1,n)):
                continue
            candidates.append((sum(c[p]!=control[p] for p in c),-n,w,c))
    _,_,w,c = max(candidates)
    return dict(word=w,deleted_exponents=deletions(w),counts=c,
                borromean=control,unlink={p:p**3 for p in MODULI},search=seen)


if __name__ == '__main__':
    result = search()
    print(result)
    Path('link-result.json').write_text(json.dumps(result,indent=2))
