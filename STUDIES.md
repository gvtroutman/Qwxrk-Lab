# Three studies, three limits

One layout trades light-rain performance for heavy-rain resilience. A brightness dip recurs in a second observing sector. A thermal advantage disappears when the surface conductance changes. These are local computational studies awaiting external review.

Open any project below in **Research desk → Portable projects → Open .qwxrk** and choose **Replay locally**. The bundled projects use fixed inputs. Replaying reproduces a calculation. The astronomy replay starts with extracted events, and the other two studies use simulations.

## Water collection | Which layout handles the worst rain rate?

**Hypothesis.** Four inward-routing rows beat straight channels at each training rate. We also compare with the original seed-43 layout, selected in an earlier search under different conditions.

We tested all 210 ways to choose four rows out of ten. In each selected row, twelve cells turn one column toward the center and the center cell routes straight. Other rows route straight. Flow is capped at 20 per cell before each move. Turns retain 97% and straight paths 99%. Only the middle three bottom outlets count. We maximized the lowest percentage captured across three uniform inflows. Ties at four decimals favor the first row combination in ascending order.

| Input per cell | Straight | Original | Selected |
| --- | --- | --- | --- |
| 0.5 units | 21.85% | 61.00% | 43.62% |
| 1 unit | 21.85% | 47.69% | 43.44% |
| 2 units | 21.85% | 25.30% | 35.83% |
| Left-heavy | 21.85% | 34.94% | 43.44% |
| Right-heavy | 21.85% | 36.71% | 43.44% |

**Result.** Rows 1, 2, 3 and 10 from the top won uniquely. The worst uniform result improved by 10.52 percentage points over the original, using unrounded differences. At nominal inflow the original still won by 4.25 points. The selected layout beat straight channels in all five cases.

**Limits.** The extra patterns place two units on one half, one in the center and zero on the other half. They were excluded from selection. The 35.83–43.62% range describes variation between scenarios. The selected design uses 48 turns versus 77 in the original. Turn count measures routing complexity only. Next, compare equal-area collectors in randomized order using measured inflows.

[Download water study](examples/catchment.qwxrk)

## Astronomy | Does a dip recur at the predicted times?

**Hypothesis.** For TIC 261136679, median dip depth in Sector 4 is positive and larger at the predicted times than a quarter period later. The target is a known signal used to check recovery. No new planet is claimed.

We used NASA TESS corrected flux from [Sector 1 at MAST](https://archive.stsci.edu/missions/tess/tid/s0001/0000/0002/6113/6679/tess2018206045859-s0001-0000000261136679-0120-s_lc.fits) and [Sector 4 at MAST](https://archive.stsci.edu/missions/tess/tid/s0004/0000/0002/6113/6679/tess2018292075959-s0004-0000000261136679-0124-s_lc.fits). Quality-zero, finite, positive readings left 18,264 and 14,642 cadences. We divided by a 401-sample running median within each sector. The filter operates on retained samples and may span gaps.

Sector 1 alone set the timing. A box least squares search of ten-minute means over 0.8–9 days selected a 6.2655853-day period, epoch 1325.510655 BTJD and duration 0.102 days. We carried those values unchanged into Sector 4. Depth is the median normalized flux one to two durations from center minus the median within half a duration. Both windows need at least ten samples. The control repeats this calculation a quarter period later.

| Observation | Events | Median depth | Event range |
| --- | --- | --- | --- |
| Sector 1 predicted | 5 | 288.9 ppm | 269.6 to 342.3 |
| Sector 1 control | 4 | −4.2 ppm | −49.8 to 37.8 |
| Sector 4 predicted | 3 | 322.7 ppm | 230.4 to 435.4 |
| Sector 4 control | 3 | 0.5 ppm | −41.8 to 14.4 |

**Result.** All three eligible Sector 4 events dimmed. Their median exceeded the control median by 322.2 parts per million. This supports recurrence at the predicted times. Event ranges describe scatter. Three events, a single comparison phase and correlated noise limit inference. Check another sector and nearby sources before interpreting the cause.

**Processing sensitivity.** For the same accepted cadences, we also divided the median uncorrected aperture flux inside each event by its local baseline and subtracted that ratio from one. The Sector 4 median was 295.0 ppm versus −9.6 ppm for the control. One raw event reached 3,170.4 ppm, far above its corrected value of 435.4 ppm. The direction persists, but the depth of that event depends strongly on processing. Inspect event 14 for systematics before estimating a physical depth.

**Rebuild from observations.** In a separate sky environment install requirements-sky.txt. Download both linked FITS files to data/sky with their original names. Compare their SHA-256 values with examples/tess-events.json. Run python tools/extract_tess.py in a disposable copy and compare its regenerated event table to the original. Event depths are rounded to tenths of a ppm before summarizing.

[Download astronomy study](examples/sector.qwxrk)

## Thermal engineering | When do fins stop helping?

**Hypothesis.** The frozen R1 finned profile transfers more heat per nominal solid volume than the flat baseline at every tested surface conductance. The simulation contradicts this hypothesis.

We solved the steady unit-temperature grid with unit internal conductance. Each exposed face loses heat in proportion to the dimensionless surface conductance h. All 924 placements of six unit-height ribs on twelve base cells were compared at each setting. The score divides flux by the number of solid cells, 12 flat or 18 with ribs.

| h | Flat | R1 finned | Relative change |
| --- | --- | --- | --- |
| 0.04 | 0.04000 | 0.04905 | +22.62% |
| 0.08 | 0.08000 | 0.09118 | +13.98% |
| 0.16 | 0.16000 | 0.16144 | +0.90% |
| 0.24 | 0.24000 | 0.21953 | −8.53% |
| 0.40 | 0.40000 | 0.31515 | −21.21% |

**Cross-check.** Seven layouts tied for best at each setting, including R1. Its six isolated ribs each lose 3h/(1+3h) and the six uncovered base cells each lose h. Dividing their sum by 18 gives the flat score h at h = 1/6 for positive h. Above that crossover even the best tested ribs lose on a per-volume basis.

**Physical validation pending.** These are sensitivity results, not measured watts. No calibrated trial data were available. Use the existing Thermal pilot R1 protocol in thermal_lab/protocol.md to register six independently manufactured pairs, log instrument uncertainty and compare measured paired gains with the nominal prediction. Report the interval and all failed quality checks.

[Download thermal study](examples/ribs.qwxrk)
