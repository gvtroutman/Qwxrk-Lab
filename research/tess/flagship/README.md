# Reproduce the Sector 8 forecast

This is a timing-recovery study of a known target. No outside review or new discovery is claimed. Keep the extracted folder structure. Read PROTOCOL.md before consulting the results if you want to check the decision independently.

## Three ways to check the study

1. Open site/forecast.html offline. Change flux processing or window duration. Inspect phase 8/16 and missing cycle 33. Review manuscript.pdf or edit manuscript.docx.
2. Extract site/qwxrk-lab.zip in a separate directory. Follow its README to set up Python 3.12. Choose Research desk > Portable projects > Open .qwxrk and select examples/forecast.qwxrk. Replay locally. The forecast@1 plugin checks the frozen event table and repeats the summary. Earlier installations need the updated plugin. A replay uses the same measurements.
3. To rebuild from the observations, use a separate Python 3.12 virtual environment. Run the following commands from the root of this kit. Compare SHA256SUMS.txt with your extracted files before running any code. For a new copy from MAST, compare each file hash against sources.json. The package installation can require internet access. The calculations use only the supplied files.

~~~sh
python -m pip install --only-binary=:all: -r requirements.txt
python research/tess/flagship/rebuild.py
python research/tess/flagship/crosscheck.py
~~~

The first script verifies three source hashes, reruns the original Sector 1 timing search and Sector 4 comparison, checks timing within 1e-9 day and requires exact agreement on event tables and summary. The second implementation uses Python medians with edge padding and the frozen timing values. It independently calculates the six primary depths from Sector 8. It shares the FITS reader and observations. Neither script changes the reference files. To regenerate a separate table, pass --output new-events.json to rebuild.py.

## Data dictionary and sources

The data/sky folder contains original NASA TESS SPOC light curves from the Mikulski Archive for Space Telescopes. For a fresh download, use the exact URLs in research/tess/flagship/sources.json. Keep the filenames. The project MIT license applies to original software. Credit NASA TESS and MAST separately for observations. See Huang et al. (2018), https://arxiv.org/abs/1809.05967 for the previously reported system.

events.csv lists candidate windows intersecting the retained time span. Phase is in sixteenths of a period, width in percent of the nominal duration, center in BTJD, inside and outside in retained samples, and depth columns in ppm. Blank depth means insufficient coverage or unusable flux. JSON event depths are integers in tenths of a ppm. Phase 0 and 4 at width 100 form the primary comparison. The matched bootstrap uses cycles 31, 32 and 34. The same cycles contribute to multiple phase offsets. No correction for correlated noise is implied.

## Independent review worksheet

Record the version, environment, input hashes and any deviations. For a blind calculation, implement the protocol before opening the expected project. Compare event eligibility, each median and the sign of the difference. Preserve failures. Would an alternative baseline, timing drift or neighboring source explain the result? Explain whether the phase controls are adequate and why the sparse resampling range crosses zero. Record relationships and conflicts. With permission, return a review using Evidence history > Exchange peer review. No response is sent automatically.

The pre-existing Sector 1 and 4 study is retained unchanged. The study plan was written locally before Sector 8 flux inspection, without third-party registration. The analysis cannot determine the physical cause of dimming.
