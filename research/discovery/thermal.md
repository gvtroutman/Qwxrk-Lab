## A fixed material budget

Six short fins improved normalized heat removal by 16.0% to 20.9% across four challenge conditions. This result depends on how the air interacts with the surfaces. Halving conductance for the short fins alone reversed the advantage at every setting, with losses of 20.5% to 34.6% across challenges.

## Method and interpretation

Each geometry occupies a base 12 cells wide plus 24 solid cells. Four fins of height six leave two empty columns between fins. Six fins of height four leave one. The protocol lists heights from left to right. Both have the same total exposed edge length including bare base. Shorter conduction paths and more base contacts are plausible mechanisms for the gain.

The dense steady-state solver fixes the base at one and ambient at zero. Shared faces have unit conductance. Each exposed edge transfers heat at the dimensionless setting h. The score is total heat flow divided by 36. The sparse solver independently assembles a graph Laplacian and checks energy balance. Agreement to relative tolerance 1e-10 tests implementation consistency under shared assumptions.

The screen uses h = 0.08. Four additional settings test robustness without fitting. Gain is candidate divided by baseline minus one. The sensitivity column changes only candidate h. These deterministic settings are not independent samples. The penalty is hypothetical. Neither solver predicts airflow, contact resistance or radiation.

## Falsification

Hold material, footprint, mounting and applied power constant. Measure steady base temperature rise at matched inlet speeds and record pressure drop. A repeatable higher temperature for short fins would contradict the predicted ranking at that operating point.
