# Eye-Tracking Preprocessing Runtime Benchmark

## Purpose
This compact benchmark characterizes runtime and reconstruction behavior of ten representative eye-tracking preprocessing pipelines. It is intended as supporting evidence for a dissertation, not as a separate paper.

## Experimental design
- Sampling rate: 120 Hz
- Screen: 1920 x 1080 px
- Sample counts: 2,500; 5,000; 10,000
- Missingness: 5%; 10%; 20%
- Missingness structures: random points and contiguous gaps (0.10-0.80 s)
- Additional gross outliers: 0.5%
- Pipelines: 10
- Timed repetitions: 5 after one warm-up
- Total pipeline conditions: 180
- Seed: 20260914

## Main results
The fastest pipeline was forward/backward fill (median 0.63 ms across conditions), while KNN + Winsor + Butterworth had a median runtime of 177.3 ms. Isolation Forest + Butterworth required 74.5 ms. KNN showed the strongest runtime sensitivity to missingness: at 10,000 samples with random missingness it increased from 376 ms at 5% missingness to 1.72 s at 20% missingness.

The lowest median missing-sample reconstruction error was obtained by Linear + Isolation Forest + Butterworth (1.25% of screen diagonal), closely followed by Linear + median filter (1.33%) at a small fraction of the runtime. KNN was not Pareto-optimal in any benchmark scenario.

Gap structure had a strong quality effect. For linear interpolation, contiguous gaps produced approximately 4.0 times the missing-sample error of random point missingness; for KNN the factor was 8.2.

## Interpretation
The benchmark supports two limited but useful conclusions: computational cost is operator-dependent rather than a simple function of pipeline length, and expensive learning-based preprocessing should be justified by a measurable quality gain. Absolute runtimes remain hardware-dependent and reconstruction rankings remain specific to the synthetic generator.
