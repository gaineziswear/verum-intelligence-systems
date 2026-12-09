# Walk-forward validation and forecast calibration

## Purpose

VERUM v0.3 introduces a reusable evaluation layer for timestamped probability forecasts. It is intentionally separate from the forecasting models: evaluation measures model outputs but does not train, tune, or promote a model automatically.

## Chronological splits

`chronological_splits` creates expanding-window splits from timezone-aware timestamps. It sorts input records by time, returns original record indices, and enforces a strict boundary between training and test windows. A caller must fit every transformation and model only on the returned training indices. Equal timestamps at the train/test boundary are rejected to avoid ambiguous ordering and leakage.

This is a split utility, not proof that the underlying data is leakage-free. Feature construction, labels, publication times, and source availability must also be audited.

## Probability metrics

`evaluate_probability_records` requires:
- an ISO-8601 timestamp including timezone;
- a complete mapping of at least two outcome classes to probabilities;
- probabilities in [0, 1] summing to 1 within tolerance;
- an actual outcome contained in the same class set.

It reports mean multiclass Brier score, mean log loss, and top-label confidence calibration bins. Lower Brier score and log loss are better. Calibration-bin summaries should not be interpreted with tiny samples; report bin counts and avoid presenting calibration as established when the sample is sparse.

## Required operating discipline

1. Store a forecast before the event outcome is known, with immutable timestamp, inputs, source provenance, and model version.
2. Evaluate only records whose prediction timestamp precedes the relevant information cutoff.
3. Split by time, never randomly, when estimating out-of-sample performance.
4. Keep football and racing metrics separate; do not compare scores across unlike event populations without an explicit methodology.
5. Report sample sizes and missing/invalid records alongside all metrics.
6. Do not automatically promote a model based on one aggregate score. Require a pre-registered evaluation window, baseline comparison, calibration review, and human sign-off.
7. Keep forecast publication behind the existing human approval gate.

## Current limitations

The current utility evaluates supplied predictions; it does not fetch licensed live data, fit models, perform parameter tuning, compute confidence intervals, or establish profitability. Racing data remains subject to the source-specific rights gate in DATA_POLICY.md. Political/social forecasting remains disabled under GOVERNANCE.md.
