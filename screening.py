"""Shape Field screening. Reference distance is not a probability of originality."""
import json
from functools import lru_cache
from pathlib import Path
import numpy as np

LAB = Path(__file__).resolve().parent / 'lab'
BATCH = 6720
# One non-overlapping triplet per job. Keep the old 207000... archive range separate.
MODES = (2097, 2079, 2080, 2081, 2082, 2083, 2084, 2085, 2086, 2087,
         2088, 2089, 2090, 2091, 2092, 2093, 2094, 2095, 2099, 2078, *range(2069, 2078))
CATEGORIES = [
    '🏛️ Ancient Geometry', '🧊 4D Projection', '🌀 Hyperbolic Geometry',
    '🧪 Reaction–Diffusion', '🧲 Magnetic Fields', '🍎 Gravity', '🦋 Chaos',
    '❄️ Crystal Growth', '🪢 Topology', '🧬 Hybrids', '🌿 Fractal', '🌌 Space-time',
    '💎 Crystalline', '⚛️ Quantum', '🌊 Deep Ocean', '🪐 Planetary',
    '👽 Alien Geometry', '📐 Pure Mathematics']
LABELS = dict(zip(range(2079, 2087), CATEGORIES[1:9]))
LABELS.update(zip(range(2088, 2096), CATEGORIES[9:17]))
LABELS.update({2097: CATEGORIES[-1], 2099: CATEGORIES[-1]})

def category(seed):
    return LABELS.get(seed // 10**10, CATEGORIES[0])

def start(job):
    cycle, slot = divmod(job, len(MODES))
    if not 0 <= cycle < 500_000_000:
        raise ValueError('Job outside supported seed space')
    mode = MODES[slot]
    return mode * 10**10 + (5_100_000_000 if mode == 2097 else 2_000_000_000) + 3 * cycle

def valid_model(seed, index):
    if 20700000000000 <= seed < 20701000000000 and 0 <= index < 48:
        return True
    mode, sub = divmod(seed, 10**10)
    offset = 5_100_000_000 if mode == 2097 else 2_000_000_000
    return mode in MODES and offset <= sub < offset + 1_500_000_000 and 0 <= index < 2240

@lru_cache(1)
def bank():
    def load(file):
        return json.loads((LAB / file).read_bytes())
    refs = [v['sig'][:30] + v['local'] for v in load('comparisons.json').values()]
    extra = load('controls.json')
    assert len(refs) == 202 and len(extra) == 1200
    return np.array(refs + extra), load('screening.json')

def imbalance(geo, params):
    # One surface-net vertex per sign-changing cube, as in the 48³ web preview.
    v = geo.field(*geo.grid(48), params)
    sums = np.zeros((47,47,47,3))
    counts = np.zeros((47,47,47))
    for corner in np.ndindex(2,2,2):
        sl = tuple(slice(k,k+47) for k in corner)
        x = v[sl]
        for axis in range(3):
            if corner[axis]:
                continue
            end = list(sl)
            end[axis] = slice(1,48)
            y = v[tuple(end)]
            crossing = (x < 0) != (y < 0)
            counts += crossing
            sums[crossing] += corner
            sums[...,axis][crossing] += x[crossing] / (x[crossing] - y[crossing])
    active = counts > 0
    if not active.any():
        return 0.
    points = np.rint(100 * (np.argwhere(active) + sums[active] / counts[active,None]))
    points -= points.mean(axis=0)
    rr = (points**2).sum(axis=1)
    return float(np.linalg.norm(rr @ points) / max(1., (rr**1.5).sum()))

def style(s):
    def op(tree):
        return tree[0] if isinstance(tree, list) else 'leaf'
    if s[0] == 7:
        return f'curve/{s[3]}'
    if s[0] not in (5,6):
        return 'classic'
    boundary = op(s[5][0]) if isinstance(s[5], list) else 'fixed'
    return f'{s[0]}/{op(s[1])}/{boundary}'

def screen(e, balance):
    refs, base = bank()
    delta = (refs - np.array(e['sig'][:30] + e['local']))**2
    gaps = np.sqrt(delta.sum(axis=1))
    gap = round(float(gaps[:202].min()), 7)
    pool = base['pool']
    below = sum(v < gap for v in pool)
    limits = base['limits']
    signs = []
    if base['tunnels'].get(str(e['handles']), 0) <= .05 * base['n']:
        signs.append('uncommon tunnel count')
    if np.sqrt(delta[:,23:30].sum(axis=1).min()) > limits['fold']:
        signs.append('unusual surface structure')
    if np.sqrt(delta[:,30:].sum(axis=1).min()) > limits['local']:
        signs.append('unusual local geometry')
    if balance > limits['balance']:
        signs.append('strong asymmetry signal')
    if base['styles'].get(style(e['params']), 0) <= .05 * base['n']:
        signs.append('uncommon formula structure')
    close = bool(gaps.min() < limits['near'])
    rare = below * 5 >= len(pool) * 4
    reason = ('Close comparison model' if close else 'Below 97 rebuilds' if e['hits'] < 97
              else 'High geometric rarity' if rare else ' · '.join(signs) if len(signs) >= 2
              else 'Below selection thresholds')
    return dict(rarity=round(100 * below / len(pool),1), below=below, signs=signs,
                reason=reason, close=close, pick=not close and e['hits'] >= 97 and (rare or len(signs) >= 2))

def repeat(x, y):
    gap = np.linalg.norm(np.subtract(x['sig'][:30], y['sig'][:30]))
    return gap < .65 or (x['handles'] == y['handles'] and
            np.hypot(gap, np.linalg.norm(np.subtract(x['local'], y['local']))) < 1.)
