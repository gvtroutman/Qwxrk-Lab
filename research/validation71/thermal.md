# Thermal comparison | Awaiting measurements

No team, calibration, run order or outcome has been supplied. Use the enclosed setup.json to register one new trial. Preserve the original raw logs separately.

## What to compare

Read each list as heights across 12 equal columns of the same base. Keep material, total fin volume, base dimensions, contact method, orientation and heat source fixed. A has four tall fins and B has six short fins.

- A = [6,0,0,6,0,0,6,0,0,6,0,0]
- B = [4,0,4,0,4,0,4,0,4,0,4,0]

Record actual dimensions, tolerances, contact preparation, probe location, loss correction, ambient conditions and target airflow in setup. Before freezing, define stabilization criteria, averaging duration, sampling interval and a stop rule if equilibrium is not reached. Use the same criteria for both parts. Keep raw timestamps and time series for review.

## Trial sheet

Measure base_C and ambient_C in degrees Celsius, power_W as net heating power in watts after losses and air_m_s as airflow in meters per second. For each randomized run, enter one steady-window summary per channel before the registered additive sensor corrections. Record calibration residuals after correction. Ensure the bounds include uncertainty in net power and heat loss. Retain the power calculation separately.

Match corrected power to within 2% of A, ambient temperature within 2 degrees and airflow within 0.1 m/s. Flag drift or loss of contact. A temperature rise or power interval that includes zero cannot support a positive conductance comparison. Record the failure instead of substituting another pair.

Compute each conductance proxy as net power divided by temperature rise. Average the six within-pair relative gains B/A minus one. The threshold is 0.05. The model screen predicted about 21.68% at equal conductance. This is a reference scenario with no established conversion to bench conditions. Restricted airflow reversed the simulated advantage. Inspect airflow and contact effects before interpreting a disagreement.
