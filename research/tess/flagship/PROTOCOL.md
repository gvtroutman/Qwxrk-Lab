# Forecast check | TIC 261136679 | protocol 01

Local analysis plan recorded before downloading or inspecting the Sector 8 flux in this investigation. This is a known target. This plan is not externally registered or timestamped.

Question: does the frozen Sector 1 schedule still select positive median dimming in Sector 8, exceeding the median a quarter cycle later? Use the archived Sector 1 period, epoch and duration in tess-events.json without refitting. Sector 4 is the previously examined comparison. Sector 8 is the sole new test. Keep all outcomes.

Use the SPOC two-minute light curves at MAST. Retain QUALITY == 0, finite time and finite positive PDCSAP_FLUX. Divide corrected flux by a 401-retained-sample median filter per sector, nearest edge padding. At predicted event j, center = epoch + j * period. Quarter-cycle control adds period/4. Inside means absolute time offset below half the duration. Outside means strictly between one and two durations. Require at least ten points in both windows. Corrected depth = 1,000,000 times (outside median minus inside median). For raw SAP_FLUX use the same samples and 1,000,000 times (1 minus inside median divided by outside median). Flag unusable raw windows. Round event depths to tenths of a ppm before aggregation.

Primary: use all eligible windows per group. Require at least three predicted and three control windows, otherwise mark insufficient coverage. Pass if the predicted corrected median is positive and strictly greater than the corrected control median. Report the difference of medians, including negative results. This checks timing recovery only.

Secondary: compare raw depths, vary duration to 0.8 and 1.2 times nominal, and examine the other 15 phases at increments of 1/16 period. For cycles with both windows, omit each cycle in turn and enumerate the paired bootstrap of the difference of medians (all ordered n-tuples with replacement, linear 2.5 and 97.5 percentiles). Report matched-cycle results separately. Do not treat sparse bootstrap limits as calibrated coverage or phase ranks as p-values. Do not tune the primary forecast.
