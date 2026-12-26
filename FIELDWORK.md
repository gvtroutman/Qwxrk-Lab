# Three experiments to reproduce

Open the public site or choose a template under **Research desk > Portable projects**. After desktop setup you can also replay the bundled examples from the project directory.

~~~sh
python qwxrk.py run examples/transit.qwxrk
python qwxrk.py run examples/rain.qwxrk
python qwxrk.py run examples/grid.qwxrk
~~~

A browser download contains the current inputs and computed result. Use **Open .qwxrk** in the Research desk, choose **Replay locally** and inspect the evidence history. Save the original before changing a design. Changed browser inputs produce a second revision with the baseline fingerprint.

## Astronomy | Is the dip sensitive to the window?

The 61 folded bins come from NASA TESS Sector 1, TIC 261136679. The exact [MAST light curve](https://archive.stsci.edu/missions/tess/tid/s0001/0000/0002/6113/6679/tess2018206045859-s0001-0000000261136679-0120-s_lc.fits) is linked in the project. The illustration is schematic. The plotted brightness comes from the observations.

The desktop sky pipeline in citizen.py selects good corrected flux, normalizes it with a 401-sample median filter, searches ten-minute averages for periodic dips, then folds the original normalized points at the selected period of about 6.2656 days. Each plotted bin represents a median. The file stores offsets in thousandths of an hour and flux changes in tenths of a part per million.

Start with a 60-minute half-window. The median of the 36 baseline bins at least two hours from center minus the median of the 13 central bins is 293.55 ppm. The result field stores hundredths of a ppm. Compare 30, 60 and 90 minutes. Keep the baseline fixed and report all three values, including any weakened dip.

**Next question.** Does the dip persist in a separate sector at the same period? Record the sector, file, preprocessing, gaps and timing assumptions. The browser replays a calculation on existing folded bins. This exercise cannot confirm a new planet. Credit NASA TESS and MAST when sharing derived results and consult the archive's attribution instructions.

## Passive water collection | Where does capacity stop helping?

The starting layout is the best of 128 simulated candidates from examples/water.qwxrk with seed 43 and capacity 35. Each of ten rows has thirteen cells. One unit of rain falls per cell. Before routing, the model caps each cell's flow. Straight paths retain 99% and turns retain 97%. Edges clip to the outer column. Only the center three bottom outlets count toward capture.

At capacity 35, this layout captures 61.00% of 130 units. Divide capture_basis_points by 100 to get percent. Test capacities 10, 20, 35 and 50 with the same layout. Find the first capacity at which a further increase has no effect. The older water-retest project performs a fresh search and can select a different design.

**Next question.** Do inward channels outperform a straight control at matched inflow? Use Field trials to plan a paired collection test. Hold roof area, slope, input and collection time fixed. Randomize trial order. Record overflow, losses, failures and collected volume for each pair. Model units have no calibrated physical conversion. This is a rain routing study, with no claims about water quality or atmospheric yield.

## Discrete mathematics | Can twelve points fit?

The starter has eight points and zero collinear triples. Add four points to reach twelve. For every triple A, B, C the verifier checks whether (Bx-Ax)(Cy-Ay) equals (By-Ay)(Cx-Ax). Exact equality identifies a straight line, including vertical and shallow lines. A line with four points contributes four triples.

A six-row grid holds at most twelve legal points because each row holds at most two. A valid twelve-point witness attains that bound. The JSON coordinates count columns and rows from zero, starting at the upper left.

**Next question.** Which two-point starting rows can extend to a full placement? Save witnesses. Distinguish a failed attempt from an exhaustive proof. For a larger search use the desktop no-three-in-line module. Solving this small instance does not settle the general problem.

## Share a useful result

Provide the project file, replay receipt, method, credit, sources and remaining uncertainty. Identify changed inputs and unsuccessful attempts. Check permissions, remove private details and follow the receiving project's submission process. The site itself does not collect or submit results.
