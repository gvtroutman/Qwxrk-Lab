---
title: 'Polycubes with two or more cavities: exhaustive counts through 24 cells'
author: "[[CONFIRM: author names and affiliations]]"
date: 'Draft, 26 December 2026. Not submitted. Not peer reviewed.'
bibliography: paper.bib
---

# Abstract

A polycube is a finite face-connected set of unit cubes in the cubic lattice. A cavity is a finite component of its complement. We count all polycubes with at least two cavities and at most 24 cells, up to translation, rotation, and rotation with reflection. The smallest have 17 cells. Polycubes with three cavities first appear at 21 cells, and none with 24 or fewer cells has four or more. At 24 cells there are 3,492,552,810,544 fixed polycubes with exactly two cavities and 455,390,508 with exactly three. Our totals match the two sizes previously published, 17 and 18. Instead of enumerating all polycubes, we enumerate possible cavity layouts using a projection inequality and then count the connected solids that enclose each one. We classify the results by cavity volume and by symmetry. The counts are computational. A second program that shares the layout catalogue replays the fixed counts, and no one outside the project has yet confirmed the counts from 19 to 24 cells.

# 1. Introduction

Counts of polycubes have a long computational history [@Redelmeier1981; @Aleksandrowicz2009; @Luther2011]. Polycubes that enclose empty space have received less attention. Pursey [@Pursey2026] counted all polycubes with cavities through 18 cells, corrected earlier values, and showed that the smallest cavity larger than one cell needs 15 cells. In comments on sequence A396101 [@OEISA396101], Pursey reports 16,968 fixed polycubes with 17 cells and two cavities (718 one-sided, 369 free), 590,074 fixed at 18 cells, and that at least 20 cells are needed when one of two cavities has more than one cell. Malen, Manin and Roldán study how many holes a polycube of a given size can have in general dimension [@Malen2021].

A direct search becomes impractical quickly. There are about $8.4 \times 10^{13}$ fixed polycubes with 18 cells [@Pursey2026], and only 590,074 of them have two cavities. We therefore search from the cavities outward. This lets us extend the two-cavity counts by six sizes and give the first counts we know of for three cavities.

**Contributions.** We give (1) exact counts of polycubes with two and three cavities through 24 cells under three conventions, (2) a breakdown by cavity volume and symmetry, (3) a projection inequality that makes the set of layouts finite and small, and (4) code, data, and 57 minimum-size examples.

# 2. Definitions

Cells are points of $\mathbb{Z}^3$, and two cells are adjacent if they share a face. A *solid* $S$ is a finite connected set of $n$ cells. The complement has one infinite component. Its finite components are the *cavities* of $S$. A *layout* is a set of pairwise nonadjacent, disjoint, finite connected sets of cells, considered up to translation and the 48 symmetries of the cubic lattice. *Fixed* counts identify translates. *One-sided* counts also identify rotations. *Free* counts also identify reflections.

# 3. Bounding the layouts

For a finite set $A$, let $P(A)$ be the sum of the sizes of its three coordinate projections.

**Lemma 1.** Let $S$ have $n$ cells, $e$ adjacent pairs and cavities $C_1,\dots,C_k$. Let $H = S \cup C_1 \cup \dots \cup C_k$ and $c = e-n+1$. Then
$$P(H) + \sum_i P(C_i) + c \le 2n+1.$$

*Proof.* The boundary of $S$ has $6n-2e = 4n+2-2c$ faces. Each coordinate line that meets $H$ has two extreme cells in $H$. Neither lies in a cavity, because every neighbor of a cavity cell is in $H$. Their outward faces are therefore boundary faces of $S$ facing the infinite component, which gives at least $2P(H)$ exterior faces. In the same way, each line that meets $C_i$ gives two faces between $C_i$ and $S$, so $C_i$ contributes at least $2P(C_i)$ faces. These families are disjoint. Adding them and dividing by two proves the claim. $\square$

**Lemma 2.** If the bounding box of $H$ has dimensions $X, Y, Z$, then $P(H) \ge 2(X+Y+Z)-3$. Consequently two cells that belong to cavities of $S$ are at Manhattan distance at most $n-7$.

*Proof.* $H$ is connected. Treat each cell of a projection as an edge joining its row to its column. The image of a connected set is connected, so this bipartite graph is connected on, for example, $X+Y$ vertices and has at least $X+Y-1$ edges. Summing over the three projections gives the first claim. Since $c \ge 0$, Lemma 1 gives $X+Y+Z \le n+2$. Cavity cells lie strictly inside the box, so their coordinates differ by at most $X-3$, $Y-3$ and $Z-3$, for a total of at most $n-7$. $\square$

**Lemma 3.** Let $T$ be any set of cavity cells of $S$, and let $N$ be $T$ together with all neighbors of its cells. Let $g$ be the number of coordinate values missing from the range spanned by $N$, summed over the three axes. Then $P(H) \ge P(N)+2g$.

*Proof.* $N \subseteq H$. In each projection, contract all rows and columns that meet the image of $N$ to one vertex. The graph for $H$ remains connected, so it needs at least one further edge for each missing row or column. Each axis appears in two projections. $\square$

Lemma 3 applies to partly built layouts, so it can prune during a search. Every cavity not yet placed reserves at least three more units, because $P(C) \ge 3$.

The search starts from one representative cell in each cavity and keeps the relative positions allowed by Lemmas 1 to 3. It then grows each component one neighbor at a time. Every connected component can be built in this way, so no layout is missed. For $n \le 24$, no set of five representatives survives. The search leaves 407 layouts with two cavities, 551 with three and 20 with four.

# 4. Counting the solids around a layout

Fix a layout with air cells $A$. Every neighbor of $A$ must be solid. We count the connected sets that contain these wall cells, avoid $A$, and have at most 24 cells.

If the current set is disconnected, choose one component. Any connected completion contains at least one neighbor of that component. List the available neighbors as $v_1, \dots, v_m$, and in branch $j$ include $v_j$ and forbid $v_1, \dots, v_{j-1}$. If the current set is connected, record it and apply the same rule to its proper extensions using its whole boundary. The branches are disjoint and cover every completion, so each solid is counted once without storing earlier solids. The final two or three additions are counted by formula.

A layout of $k$ cavities also collects solids that have more than $k$ cavities. None of the 20 four-cavity layouts has a connected completion with at most 24 cells. A solid with exactly three cavities is therefore counted once for each of its three pairs, and subtracting these gives the exact two-cavity counts. Each layout count is multiplied by its number of orientations.

For one-sided and free counts, we count the solids fixed by each symmetry of a layout by adding whole orbits of cells, then average using Burnside's lemma. A three-cavity solid is subtracted only for the pairs that the symmetry preserves.

# 5. Results

**Table 1.** Polycubes with exactly two cavities.

<!-- table:2 -->

| Cells | Fixed | One-sided | Free |
| ---: | ---: | ---: | ---: |
| 17 | 16,968 | 718 | 369 |
| 18 | 590,074 | 24,658 | 12,422 |
| 19 | 11,934,132 | 497,495 | 249,376 |
| 20 | 185,540,136 | 7,732,264 | 3,870,340 |
| 21 | 2,466,588,838 | 102,777,967 | 51,412,890 |
| 22 | 29,579,997,170 | 1,232,518,846 | 616,396,879 |
| 23 | 330,019,882,599 | 13,750,868,969 | 6,876,163,029 |
| 24 | 3,492,552,810,544 | 145,523,246,103 | 72,765,472,295 |


**Table 2.** Polycubes with exactly three cavities. There are none below 21 cells.

<!-- table:3 -->

| Cells | Fixed | One-sided | Free |
| ---: | ---: | ---: | ---: |
| 21 | 19,968 | 832 | 416 |
| 22 | 915,232 | 38,140 | 19,089 |
| 23 | 23,657,128 | 985,893 | 493,223 |
| 24 | 455,390,508 | 18,974,951 | 9,489,901 |


**Table 3.** Fixed counts by cavity volume. A dash means there are none.

<!-- table:volumes -->

| Cells | 1+1 | 1+2 | 1+3 | 2+2 | 1+1+1 | 1+1+2 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 17 | 16,968 | – | – | – | – | – |
| 18 | 590,074 | – | – | – | – | – |
| 19 | 11,934,132 | – | – | – | – | – |
| 20 | 185,459,496 | 80,640 | – | – | – | – |
| 21 | 2,463,449,590 | 3,139,248 | – | – | 19,968 | – |
| 22 | 29,509,885,394 | 70,111,776 | – | – | 915,232 | – |
| 23 | 328,833,978,831 | 1,185,537,576 | 267,888 | 98,304 | 23,657,128 | – |
| 24 | 3,475,622,887,168 | 16,913,355,984 | 12,266,688 | 4,300,704 | 455,311,020 | 79,488 |


No polycube with at most 24 cells has four or more cavities, and none with at most 16 cells has two. The smallest examples for each volume pattern can be read from Table 3. A second cavity needs 17 cells, a pair with volumes 1 and 2 needs 20, and three cavities need 21.

Symmetric examples are rare. Of the 72,765,472,295 free polycubes with 24 cells and two cavities, 7,698,487 equal their own mirror image.

# 6. Verification

1. **Published values.** At 17 cells our fixed, one-sided and free counts equal Pursey's. At 18 cells our fixed count equals Pursey's. Our finding that volumes 1 and 2 first occur together at 20 cells also agrees.
2. **Second counting program.** A separate program rebuilds connectivity from scratch at every step, branches in a different order and prunes using Lemma 1. It reproduces the fixed count of every one of the 978 layouts at every size.
3. **Second symmetry method.** Burnside averages over single symmetries agree with a separate count over all subgroups of each layout's symmetry group.
4. **Full rerun.** We regenerated the catalogue, every count and every table in a separate folder. All of them matched the saved files. On a desktop computer with 32 threads this took under 8 minutes, and the second count of the 127 layouts made of two single cells took 5 more.
5. **Examples.** A flood fill from outside confirms the cavities of 57 minimum-size examples, one for each contributing layout. In 57 altered copies with one wall cell removed, it confirms that a cavity has opened.

**What this does not establish.** Both programs were written within one project with substantial help from AI tools. They share the layout catalogue, the lemmas above and the counting formula for the last two cells. An error in any of these could affect both. Only the values at 17 and 18 cells have an outside comparison. A calculation by someone else, using a different method, would be valuable at 19 cells or more.

# 7. Data and code

The programs, catalogue, logs, tables and examples are in `research/two_cavities/census` of the Qwxrk Lab repository. They need Python 3.10 or later and a C++20 compiler with OpenMP. [[CONFIRM: add the archive DOI and exact commit before submission.]]

# AI usage

The programs, proofs and text were produced with extensive use of generative AI tools (OpenAI Codex and Anthropic Claude Code). [[CONFIRM: the authors must check each proof and state what they verified themselves.]]

# References
