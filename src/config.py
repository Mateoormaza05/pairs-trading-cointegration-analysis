# Date ranges
analysis_start = "2021-01-01"
analysis_end = "2026-01-01"

early_period_start = '2021-01-01'
early_period_end = '2023-12-31'
later_period_start = '2024-01-01'
later_period_end = '2026-01-19'

beta_test_periods = {
    'Full 2021-2023': ('2021-01-01', '2023-12-31'),
    '2023 Only': ('2023-01-01', '2023-12-31'),
    '2022 Only': ('2022-01-01', '2022-12-31'),
    '2021 Only': ('2021-01-01', '2021-12-31'),
    'Last 6mo 2023': ('2023-07-01', '2023-12-31'),
    '2022-2023': ('2022-01-01', '2023-12-31')
}

# Cointegration threshold
coint_pval_threshold = 0.05

# VIX regime thresholds
# Based on historical VIX distribution (2000-2025)
# - VIX < 18: Low volatility (~40th percentile, calm markets)
# - 18 ≤ VIX < 30: Medium volatility (40th-85th percentile, normal markets)  
# - VIX ≥ 30: High volatility (>85th percentile, stressed markets)
# Source: https://www.cboe.com/tradable_products/vix/

vix_low = 18   # Low/Medium volatility threshold
vix_high = 30  # Medium/High volatility threshold
transition_window = 5

# Pairs to test
pairs_to_test = [
    ("V", "MA", "Payment networks"),
    ("GOOGL", "GOOG", "Dual-class shares"),
    ("GS", "MS", "Investment banks"),
    ("MCO", "SPGI", "Credit rating agencies"),
]