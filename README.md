# Equity Pairs Cointegration Instability Analysis

## Research Question
What causes cointegration relationships between economically-linked stock pairs to break down over time?

## Motivation
Understanding why and when cointegration fails is critical for pairs trading strategies. If the cause of this breakdown is market transition periods, strategies may be adjusted to wait out certain periods. If the cause of this breakdown is hedge-ratio (beta) drift, adaptive strategy recalibration may be necessary. 

**Methodological Contribution:** This research demonstrates that full-period Engle-Granger tests can mislabel pairs as cointegrated despite lacking temporal stability. In particular, the MS/GS pair passed the full-period Engle-Granger test (p=0.019) but only showed cointegration in 0.4% of 252 day rolling windows.

## Findings

### 1. Cointegration Breakdown Severity

For our four sets of cointegrated pairs (p<0.05) across 2021-2026, their relationships are stable for only 1-45% of the time in rolling 252-day windows.

**V/MA:**
- Full-Period p-value: 0.011
- % of Windows Cointegrated: 8.9%
**MCO/SPGI:**
- Full-Period p-value: 0.006
- % of Windows Cointegrated: 34.1%
**MS/GS:**
- Full-Period p-value: 0.019
- % of Windows Cointegrated: 0.4%
**GOOGL/GOOG:**
- Full-Period p-value: 0.046
- % of Windows Cointegrated: 44.5%

### 2. VIX Regimes (Stable Vs. Transition) Have Inconsistent Effects

**Hypothesis:** Volatility regime transitions reduce cointegration stability.

**Results:** Mixed support from the 4 tested pairs. 2 pairs (V/MA, MCO/SPGI) show statistically significant reduction in cointegration during regime transitions, supporting the hypothesis. 1 pair (MS/GS) showed a statistically significant increase in cointegration during stable regimes, failing to support the hypothesis. 1 pair (GOOGL/GOOG) showed no significant changes in cointegration across stable vs. transition periods.

**Conclusion:** We fail to reject the null hypothesis. These results indicate that cointegration sensitivity to VIX regimes is pair-dependent. For V/MA and MCO/SPGI, volatility transitions reduce cointegration significantly, likely due to their economic links and parallel business models. For MS/GS, the opposite result was observed; however, this pair shows weak cointegration across rolling 252-day windows (0.4). This pair serves as a caution for full-period cointegration tests. Temporally unstable pairs are still able to pass full-period cointegration tests such as the Engle-Granger test, providing potentially misleading results. For GOOGL/GOOG, their stability likely reflects their dual-class nature.

### 3. Beta Drift Dominates Instability

**Hypothesis:** Hedge ratio evolution causes non-stationarity for stock pair spreads.

**Results:** Strong support across all 4 tested pairs. Betas (hedge ratios) drift 1-20% across 2-3 years. Even minimal beta drift (2.6%) causes spread non-stationarity. Adaptive beta strategies (60-Day Rolling Window) improved mean reversion half-lives by 70-98%.

**V/MA:**
- Static Beta Mean Reversion Half-Life: 46.1 days
- Adaptive Beta Mean Reversion Half-Life: 11.5 days
- Improvement: 75%
**MCO/SPGI:**
- Static Beta Mean Reversion Half-Life: 96.8 days
- Adaptive Beta Mean Reversion Half-Life: 6.3 days
- Improvement: 94%
**MS/GS:**
- Static Beta Mean Reversion Half-Life: 533 days
- Adaptive Beta Mean Reversion Half-Life: 10.0 days
- Improvement: 98%
**GOOGL/GOOG:**
- Static Beta Mean Reversion Half-Life: 14.5 days
- Adaptive Beta Mean Reversion Half-Life: 4.3 days
- Improvement: 70%


**Out-of-Sample Validation:**

All of our results were validated using walk-forward testing with the last 252 days held out as test data.

Adaptive strategies generalized well, with 3/4 pairs (V/MA, MCO/SPGI, GOOGL/GOOG) showing improvement on out-of-sample data.

- **V/MA:** 96% OOS improvement (vs. 75% full-period)
- **MCO/SPGI:** 95% OOS improvement (vs. 94% full-period)
- **GS/MS:** 80% OOS improvement (vs. 98% full-period)
- **GOOGL/GOOG:** 95% OOS improvement (vs. 70% full-period)

**Conclusion:** We reject the null hypothesis. These results indicate that fundamental economic relationships between stock pairs evolve over time. With out-of-sample data, adaptive beta strategies generalize well, showing improvements for 3/4 pairs. This validates that beta drift is the dominant factor in spread non-stationarity, rather than fitting noise. Furthermore, for MS/GS, even with an unstable cointegration  (0.4% across rolling windows), an adaptive beta strategy achieved 98% improvement on full-period cointegration and 80% improvement out of sample. Therefore, adaptive beta strategies continue to work even when underlying cointegration relationships are weak or unstable.

### MS/GS: Cointegration Test Failure

The MS/GS pairing reveals critical insight into cointegration testing limitations and overall failures:

**Full-Period Test Results:**
- Engle-Granger p-value: 0.019 (statistically significant at alpha=0.05)

**Rolling Window Analysis:**
- Only 0.4% of 252-day windows show cointegration
- Static beta half-life: 533 days (essentially non-stationary)

**Interpretation:** MS/GS shows that passing a full-period cointegration test does not guarantee stability. 

**Implications:** This pair demonstrates why pairs trading often fails for statistically cointegrated stock pairs. Rolling window and temporal stability analyses are necessary for trading strategies. Further, adaptive beta strategies can increase stability for temporally weak trading pairs.

## Methodology

### Strategy

**Establish Cointegration Instability Problem:**
- Test 28 economically-linked stock pairs for cointegration across 2021-2026 (Engle-Granger)
- Identify 4 cointegrated pairs (V/MA, MCO/SPGI, MS/GS, GOOGL/GOOG)
- Run rolling 252-day window cointegration test to identify temporal instability

**Test Hypotheses for Breakdown:**
- Hypothesis 1: VIX Regimes:
    - Classify periods as stable vs. transition based on VIX thresholds
    - Compare and analyze cointegration frequency across regimes (stable/transition)
    - Statistical tests for further analysis (z-tests, t-tests, Confidence Intervals, Cohen's h)
- Hypothesis 2: Beta Drift
    - Calculate beta across various time periods
    - Measure beta drift magnitude
    - Test spread stationarity with static beta strategy vs. adaptive beta strategies (60-day rolling window)
    - Compare mean reversion half-lives across strategies

**Evaluate Solutions:**
- 60-day Rolling Window Adaptive Beta
- Measure improvements in stationarity and mean reversion across strategies

### VIX Regime Threshold Classification

VIX regimes were classified using 10-day moving average with thresholds:
- **Low volatility:** VIX < 18
- **Medium volatility:** 18 <= VIX <= 30  
- **High volatility:** VIX > 30

**Justification:**
- Historical median VIX = 17-18
- VIX > 30 corresponds to market stress events
- Distribution: 48% low volatility, 47% medium, 4.5% high

**Sensitivity Analysis:** Tested alternative thresholds (15/25, 20/35). Results across specifications:
- 15/25: 29 regime changes, 18%/68%/14% distribution
- **18/30 (Selected):** 46 regime changes, 48%/47%/5% distribution
- 20/35: 30 regime changes, 63%/37%/1% distribution

The selected thresholds (18/30) provide the most regime changes for temporal analysis while maintained a balanced and realistic distribution of volatility periods.

### Out-of-Sample Validation

Critical to the research methodology, all adaptive beta results were validated using a walk-forward testing method:
- Training Period: 2021-01-01 - 2024-01-01
- Test Period: Last 252 trading days held out to avoid look-ahead bias
- Method: Beta calculated using past data
- Result: Strategies generalized well (3/4 pairs improved performance), confirming market dynamics

## Project Structure
```
equity-pairs-cointegration/
|-- notebooks/
|   |-- 01_data_collection.ipynb       # Download and visualize 28 pairs
|   |-- 02_cointegration.ipynb         # Engle-Granger tests
|   |-- 03_spread_analysis.ipynb       # Spread statistics and VIX trends
|   |-- 04_regime_analysis.ipynb       # VIX regime hypothesis testing
|   |-- 05_beta_drift_analysis.ipynb   # Beta drift analysis + adaptive strategies
|   |-- 06_visualizations.ipynb        # Comprehensive plots
|-- src/
|   |-- config.py                      # Configuration parameters
|   |-- utils.py                       # Helper functions
|-- data/                              # Generated data files
|   |-- regime_df.csv
|   |-- v_ma_results.csv
|   |-- mco_spgi_results.csv
|   |-- ms_gs_results.csv
|   |-- googl_goog_results.csv
|-- README.md
|-- requirements.txt
```

## How to Run

```bash
# Clone repository
git clone https://github.com/Mateoormaza05/equity-pairs-cointegration.git
cd equity-pairs-cointegration

# Install dependencies
pip install -r requirements.txt

# Launch Jupyter
cd notebooks
jupyter notebook

# Run notebooks sequentially: 01 -> 02 -> 03 -> 04 -> 05 -> 06
```

## Requirements

- **Python 3.8+**
- **Required packages:**
  - `yfinance` - Financial data download
  - `pandas` - Data manipulation
  - `numpy` - Numerical computing
  - `statsmodels` - Statistical tests
  - `matplotlib` - Visualization
  - `scipy` - Scientific computing

Install all dependencies:
```bash
pip install -r requirements.txt
```

## Research Implications

### Pairs Trading
- **Static hedge ratios fail** - economic relationships evolve, requiring adaptation and recalibration
- **VIX regimes have inconsistent explanatory power** - relationship-specific dynamics factor into VIX impacts on cointegration frequency
- **Adaptive strategies are necessary and effective** - the 60-day rolling window adaptive beta strategy provided significant improvements to spread stationarity and mean reversion half-life
- **Cointegration is a dynamic process** - cointegration is clearly episodic, and even stable relationships can fail, calling for continuous monitoring

### Statistical Analysis
Full-period cointegration tests (Engle-Granger) can be misleading. Long-term cointegration masks temporal instability.

## Limitations
- **Sample Period:** The 2021-2026 period contains unusual market conditions.
- **Asset Class:** This analysis is limited to US equities. Implications in options, crypto, or other classes are not explored.
- **Descriptive Analysis:** This research focuses on understanding breakdown mechanisms, not predictive modeling for pairs trading.
- **Sample size:** Only 4 cointegrated pairs were identified for further analysis.

## Author
**Mateo Dinesen Ormaza**
mormaza05@icloud.com | [LinkedIn](https://www.linkedin.com/in/mateo-ormaza2/) | [GitHub](https://github.com/Mateoormaza05)



