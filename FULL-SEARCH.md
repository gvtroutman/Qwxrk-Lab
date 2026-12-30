### Full Shape Field searches

Open [Worth a look](http://127.0.0.1:8731/picks) on the local coordinator, or follow the link in the shape gallery. Updated workers alternate full genetic jobs with adaptive jobs using even and odd standard shape IDs. Mission jobs remain independent. Update all workers for consistent coverage. Older workers retain the adaptive path.

Full searches run three populations of 2,240 attempts each. Half of each population uses genetic programming. A deterministic rotation covers 29 modes in 18 categories, including curved boundaries. Workers check shortlisted meshes at three resolutions and run up to 100 randomized rebuilds per finalist. A passing finalist must complete all trials. Workers audit their own results. The coordinator suppresses recent repeats and stores completed batches in the archive. Full and adaptive scores stay separate.

The latest 48 picks have at least 97 successful rebuilds, no close match and either 80% geometric rarity or two unusual features. Rarity compares nearest distance to 202 library models against 70 historical distances. The extra screen adds 1,200 generated ring and ellipsoid controls and uses thresholds from 68 prior submissions for surface structure, local geometry, asymmetry, tunnel count and formula structure. These are screening heuristics. Historical originality requires independent research. Seen picks are stored per browser.

Run `python -m unittest test_full_shapes test_shape_search` in the project environment for the full search and adaptive regression tests.
