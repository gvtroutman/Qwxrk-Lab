# A census of polycubes with two or more cavities

Qwxrk Lab | Local computational results for independent review

## Start here

Open explorer.html offline. Select two or three cavities, a size, a volume partition and a counting convention. Choose a geometry to see symmetry counts and slices of its smallest known solid. The sample stays at its first size even when you select a larger size. The wall control changes only the sample, and its opened version is a diagnostic test case. It does not change the census totals.

Coverage is exhaustive within the search model for face-connected solids of at most 24 cells with at least two cavities. There are no examples below 17, no triples below 21 and no examples with four or more cavities through 24. Single-cavity and cavity-free solids are outside the census. The search uses the simple cubic lattice and six-neighbor connectivity for both solid and air. A cavity is a finite component of the complement. Edge and corner contacts do not join components.

## Files and conventions

* census.csv gives totals by size, cavity count and unordered volumes. Use volumes='all' for totals. Adding these rows back to the other rows double counts. Missing volume classes in the covered range have count zero.
* geometry.csv records one representative of the unordered air components under translation and all 48 signed axis permutations. IDs refer to this release. Coordinates provide a portable key. Shapes are individually normalized, and distances are the sorted minimum Manhattan distances between each pair of components. Walls counts distinct cells forced solid by face adjacency to the cavities. Orientations counts translated-normalized images.
* layouts.csv counts exact geometries by size. symmetry.csv further splits each row by the orders of the full symmetry group of the solid and its proper rotation subgroup. These orders do not uniquely identify a group. The identity is included. An achiral solid has an orientation-reversing symmetry. A chiral solid can still have rotational symmetry.
* sequences.csv lists terms from the first size of each family through 24. These are related projections of the same data, without any claim of novelty or separate publication eligibility.
* census.sqlite provides these five tables and a classified view. For example, the following query counts fixed solids with no nonidentity symmetry.

```sql
SELECT cells, cavities, SUM(fixed) AS asymmetric
FROM classified WHERE order_full = 1
GROUP BY cells, cavities ORDER BY cells, cavities;
```

* fixtures.json contains connected solids as lists of occupied integer triples and expected cavities as lists of empty components. Each geometry has a minimum-size example. A case ending in -opened removes one wall cell while preserving solid connectivity. A solid block is a negative control. The examples test topology and do not establish enumeration completeness.

Fixed identifies translations. One-sided identifies translations and proper rotations. Free also identifies reflections. For one-sided count R and free count F, achiral_free = 2F-R and chiral_pairs = R-F. Each mirror pair counts once in chiral_pairs.

## Mathematical coverage

Let n be solid volume, e the number of face contacts and c=e-n+1 the cycle rank. Write P for the sum of three coordinate projection sizes. Fill all cavities C to obtain H. The extreme faces of each coordinate line in H are exterior faces and each C contributes at least 2P(C) internal faces. Comparing with boundary area 6n-2e yields

    P(H) + sum P(C) + c <= 2n+1 <= 49.

Each projected pixel is an edge in a connected bipartite graph on row and column coordinates. For bounding dimensions X,Y,Z this gives P(H) >= 2(X+Y+Z)-3. Hence X+Y+Z <= 26 and two cavity cells, being strictly interior, are at most 17 Manhattan steps apart.

For any partial selection of cavity cells their closed face neighborhood N lies in H. Let g count missing axis values inside its extents. In each projection contract all vertices incident to required pixels to a single vertex. Connecting missing coordinates needs at least one extra edge per missing value. Thus P(H) >= P(N)+2g. The same argument applies to any subset of selected components. Each omitted cavity reserves at least three additional projection units.

patterns.py grows singleton representatives of separate cavities, screens displacements by the preceding inequalities, then expands each component by face-connected growth. Every connected component admits such an order. The search rejects any five representatives and retains 407 pair, 551 triple and 20 quadruple layouts. No quadruple admits a connected completion in range.

## Enumeration and symmetry

count.cpp requires surrounding walls, forbids selected air and branches by the first allowed neighbor of one component that is included in a completion. Earlier choices are excluded in later branches. Once connected use the entire boundary. With two additions left count boundary pairs and paths through one boundary cell into the next layer.

For three additions to a connected prefix let B be the allowed boundary of size m. Three sites in B give choose(m,3). Each allowed outside site q adjacent to k members of B permits k(m-1)-choose(k,2) choices of two boundary sites. With one boundary site b, either choose two outside neighbors of b or follow a path b,q,r with q and r outside B. A triangle is impossible on this lattice, so such a path has a unique middle site. This shortcut is used only for already connected prefixes.

groups.py constructs all subgroups of each layout stabilizer. subgroups.cpp adds complete orbits of sites to count invariant completions. For each subgroup subtract exact counts of all strict supergroups, largest first. Multiply by layout orientations. Each triple appears as three marked pairs. For each omitted component subtract the corresponding contribution from the pair bin using the subgroup preserving that omitted component. This corrects pair symmetry even when a symmetry permutes cavities. After correction a fixed bin of size X with full order h and proper order r gives Xh/48 free and Xr/24 one-sided solids.

A second calculation uses individual transformations in symmetric.cpp and Burnside averaging. Each invariant triple contributes one subtraction per fixed omitted component. build.py checks both symmetry totals per layout, nonnegativity, divisibility, marked-pair multiplicities and every row of baseline.csv (the earlier two-cavity census through 23 and three-cavity census through 24). replay.py rebuilds components by fresh floods with cycle pruning and a two-addition shortcut on 851 layouts. It skips the 127 singleton pairs. replay_pairs.py covers those by splitting the same search across processes. The checks share catalogue and some search logic. All 978 layouts now have a second fixed count at every size. Independent confirmation is pending.

## Reproduction

Use Python 3.10+ with assertions enabled, g++ with C++20 and OpenMP, and run commands here. No network or external Python packages are required.

* python build.py checks the saved enumeration logs and rebuilds CSV and SQLite output.
* python fixtures.py verifies all saved examples by flooding from outside a padded box and then labeling enclosed air.
* python reproduce.py rebuilds the tables, voxel examples and explorer from the saved logs.
* python reproduce.py --fresh regenerates the catalogues and runs all searches. Use an extracted copy to preserve the original logs. Parallel output order may vary.

The source is sized for 24 cells. Larger searches require reviewing the projection bound, storage sizes, terminal shortcuts and multiplicity corrections.
