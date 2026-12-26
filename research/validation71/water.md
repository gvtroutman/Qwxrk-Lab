# Passive rain collection | Awaiting measurements

No team, calibration, run order or outcome has been supplied. Use the enclosed setup.json to register one new trial. Preserve the original raw logs separately.

## What to compare

Use ten identical rows of 13 lanes. Each entry gives one row's horizontal step, with positive values pointing right. Collect the combined discharge of the three central lanes. Compare equal catchment area, material, slope, delivery pattern and collection duration.

- A = [1,1,1,1,1,1,0,-1,-1,-1,-1,-1,-1]
- B = [1,1,1,1,1,0,0,0,-1,-1,-1,-1,-1]

Before freezing, document channel dimensions, target delivery mass and duration, distribution check, drain time, tare procedure, initial wetness and the rule for rejecting spills outside the measurement area. Use the same starting condition for each trial. Record tare weights and recheck the scale against its reference.

## Trial sheet

Enter caught_g and input_g as tared collected and delivered mass in grams, ambient_C in degrees Celsius and tilt_deg in degrees. Use readings before the registered additive correction. Measure spill separately. For each run log spill, residual held water and unaccounted mass in observations.txt with its pair and design. Investigate large discrepancies against the registered measurement bounds.

Match corrected delivery mass within 2% of A, ambient temperature within 2 degrees and tilt within one degree. Flag leaks, incomplete drainage and unexplained mass gain. Keep measured losses in the denominator.

For each design divide collected mass by delivered mass. Average the six within-pair differences B minus A. The threshold is 0.05, or five percentage points. The screen predicted about 25.63 percentage points under dimensionless model conditions. Uniform distribution, retention and drainage are alternative explanations to investigate. A single condition cannot establish performance across all rainfall rates.
