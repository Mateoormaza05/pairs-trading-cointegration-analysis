from config import analysis_start, analysis_end, beta_test_periods
import yfinance as yf
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.stattools import coint, adfuller
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep
from scipy import stats
import numpy as np 

# download yfinance data for stock
def get_data(ticker, start=analysis_start, end=analysis_end):
    """
    Download stock data from Yahoo Finance.
    
    :param ticker: stock name
    :param start: beginning date
    :param end: ending date
    """
    return yf.download(ticker, start, end)[('Close', ticker)]

# download yfinance data for pair of stocks
def get_pair_data(ticker1, ticker2, start=analysis_start, end=analysis_end):
    """
    Download stock data from Yahoo Finance for 2 stocks.
    
    :param ticker1: first stock name
    :param ticker2: second stock name
    :param start: beginning date
    :param end: ending date
    """
    df = yf.download([ticker1, ticker2], start=start, end=end, progress=False)['Close']
    return df[ticker1], df[ticker2]

# download and plot yfinance data for pair of stocks
def download_plot(ticker1, ticker2, start=analysis_start, end=analysis_end):
    """
    Download stock data from Yahoo Finance for 2 stocks and plot them.

    :param ticker1: first stock name
    :param ticker2: second stock name
    :param start: beginning date
    :param end: end date
    """
    stock1 = yf.download(ticker1, start, end)[("Close", ticker1)]
    stock2 = yf.download(ticker2, start, end)[("Close", ticker2)]
    
    data = pd.DataFrame({ticker1: stock1, ticker2: stock2})
    data.plot(figsize=(12, 6), title=f"{ticker1} vs. {ticker2} Stock Prices", ylabel="Price($)")

# test cointegration for pair of stocks
def test_pair_cointegration(ticker1, ticker2, start=analysis_start, end=analysis_end):
    """
    Test for cointegration between two stocks using Engle-Granger test.

    :param ticker1: first stock name
    :param ticker2: second stock name
    :param start: beginning date
    :param end: end date
    :return: p-value for Engle-Grenger cointegration test
    """
    stock1 = yf.download(ticker1, start, end)[('Close', ticker1)]
    stock2 = yf.download(ticker2, start, end)[('Close', ticker2)]
    
    _, pvalue, _ = coint(stock1, stock2)
    
    return pvalue

# calculate OLS beta
def calc_beta(stock1, stock2):
    """
    Calculate beta (hedge ratio) using OLS regression.

    :param stock1: first stock name
    :param stock2: second stock name
    :return: dictionary of OLS parameters (beta, alpha, n_obs, r_squared)
    """
    df = pd.DataFrame({'y': stock1, 'x': stock2}).dropna()
    X = sm.add_constant(df['x'])
    model = sm.OLS(df['y'], X).fit()
    
    return {
        'beta': model.params.iloc[1],
        'alpha': model.params.iloc[0],
        'n_obs': len(df),
        'r_squared': model.rsquared
    }

# calculate OLS beta for specific period
def calc_beta_period(ticker1, ticker2, start, end):
    """
    Calculate beta (hedge ratio) across time-period using OLS regression.

    :param ticker1: first stock name
    :param ticker2: second stock nam
    :param start: beginning date
    :param end: ending date
    :return: beta calculation 
    """
    df = yf.download([ticker1, ticker2], start=start, end=end, progress=False)['Close']
    
    stock1 = df[ticker1]
    stock2 = df[ticker2]

    return calc_beta(stock1, stock2)

# calculate mean reversion of half-life
def calc_half_life(spread):
    """
    Calculate mean reversion half-life using AR(1) model.
    
    :param spread: pandas Series of spread values
    :return: mean reversion half-life calculation
    """
    spread_lagged = spread.shift(1)
    delta_spread = spread - spread_lagged
    
    model = sm.OLS(delta_spread.dropna(), spread_lagged.dropna()).fit()
    beta = model.params.iloc[0]
    phi = 1 + beta
    
    half_life = -np.log(2) / np.log(phi)
    return half_life

# Augmented Dickey-Fuller Test
def test_spread_stationarity(spread, pair_name):
    """
    Test spread stationarity using Augmented Dickey-Fuller test.
    
    :param spread: pandas Series of spread values
    :param pair_name: name of stock pair
    :return: dictionary of statistical calculations (adf_stat, p_value, is_stationary, critical_values)
    """
    result = adfuller(spread.dropna())

    adf_stat = result[0]
    pvalue = result[1]
    critical_values = result[4]

    print(f"\n{pair_name}")
    print(f"ADF Statistic: {adf_stat:.4f}")
    print(f"p-value: {pvalue:.6f}")
    if pvalue < 0.05:
        print("Stationary")
    else:
        print("Not Stationary")


    return {
        'adf_stat': adf_stat,
        'p_value': pvalue,
        'is_stationary': pvalue < 0.05,
        'critical_values': critical_values
        }

# rolling window cointegration test
def rolling_coint(stock1, stock2, window=252):
    """
    Calculate rolling cointegration p-values between two stocks.
    
    :param stock1: name of first stock
    :param stock2: name of second stock
    :param window: time-frame for rolling test
    :return: pandas Series with cointegration p-values across rolling windows
    """
    df = pd.concat([stock1, stock2], axis=1).dropna()
    stock1 = df.iloc[:, 0]
    stock2 = df.iloc[:, 1]
    dates = []
    pvalues = []
    for i in range(window, len(stock1)):
        slice1 = stock1.iloc[i - window:i]
        slice2 = stock2.iloc[i - window:i]
        _, pvalue, _ = coint(slice1, slice2)
        date = stock1.index[i]
        dates.append(date)
        pvalues.append(pvalue)
    return pd.Series(pvalues, index=dates)

# compare half-lives by regime
def compare_hl_regime(spread, regime_df, pair_name):
    """
    Compare spread mean-reversion half-lives across VIX regimes.
    
    :param spread: pandas Series of mean reversion spread time-series
    :param regime_df: pandas DataFrame with regime indicators
    :param pair_name: name of stock pair
    :return: dictionary with statistics on spread across regimes (full, stable, transition, ratio, n_stable, n_transition)
    """
    spread_df = spread.to_frame('spread')

    merged = pd.merge(
        spread_df,
        regime_df[['Date', 'is_transition']],
        left_index = True,
        right_on = 'Date',
        how = 'inner'
    )

    stable_spread = merged[~merged['is_transition']]['spread']
    transition_spread = merged[merged['is_transition']]['spread']

    hl_full = calc_half_life(spread)
    hl_stable = calc_half_life(stable_spread)
    hl_transition = calc_half_life(transition_spread)

    print(f"\n{pair_name} Half-Life Analysis:")
    print(f"  Full period: {hl_full:.1f} days (n={len(spread)})")
    print(f"  Stable periods: {hl_stable:.1f} days (n={len(stable_spread)})")
    print(f"  Transition periods: {hl_transition:.1f} days (n={len(transition_spread)})")

    ratio = hl_transition / hl_stable
    print(f"  Ratio (transition/stable): {ratio:.2f}x")
    
    if ratio > 1.5:
        print(f"Mean reversion is {ratio:.1f}x SLOWER during transitions")
    elif ratio < 0.67:
        print(f"Mean reversion is FASTER during transitions")
    else:
        print(f" Half-life is similar across regimes")
    
    # Return results
    return {
        'full': hl_full,
        'stable': hl_stable,
        'transition': hl_transition,
        'ratio': ratio,
        'n_stable': len(stable_spread),
        'n_transition': len(transition_spread)
    }   


# compare cointegration across stable vs. transition market regimes
def compare_regimes(merged_df, pair_name):
    """
    Compare cointegration statistics across VIX regimes.


    :param merged_df: pandas DataFrame with market status indicator and associated cointegration p-values
    :param pair_name: stock pair name
    """
    stable = merged_df[~merged_df['is_transition']]['pvalue']
    transition = merged_df[merged_df['is_transition']]['pvalue']
    
    print(f"\n{pair_name}:")
    print(f"  Stable periods:")
    print(f"    Mean p-value: {stable.mean():.4f}")
    print(f"    Cointegrated: {(stable < 0.05).mean():.1%}")
    print(f"  Transition periods:")
    print(f"    Mean p-value: {transition.mean():.4f}")
    print(f"    Cointegrated: {(transition < 0.05).mean():.1%}")

# t-test for difference between two means (p-values in stable vs. transition market regimes)
def ttest_means(merged_df, pair_name):
    """
    t-test for difference between mean p-values.

    :param merged_df: pandas DataFrame with market status indicator and associated cointegration p-values
    :param pair_name: stock pair name
    """
    stable_pvals = merged_df[~merged_df['is_transition']]['pvalue']
    transition_pvals = merged_df[merged_df['is_transition']]['pvalue']
    
    t_statistic, pvalue = stats.ttest_ind(stable_pvals, transition_pvals)
    
    print(f"\n{pair_name:}")
    print(f"t-test statistic: {t_statistic}")
    print(f"p-value: {pvalue}")

# calculate Cohen's h effect size for difference between proportions (p-values above or below threshold)
def cohen_h(p1, p2):
    """
    Cohen's h effect size for difference between cointegration proportions.
    
    :param p1: cointegration proportion for one regime
    :param p2: cointegration proportion for other regime
    :return: Cohen's h statistic
    """
    h = 2 * (np.arcsin(np.sqrt(p1))- np.arcsin(np.sqrt(p2)))
    return h

# z-test for difference of cointegrated periods across stable vs. transition market regimes
def ztest_props(merged_df, pair_name):
    """
    z-test for difference in cointegration proportions.

    :param merged_df: Takes pandas DataFrame with market status indicator and associated cointegration
    p-values and stock pair name
    :param pair_name: stock pair name
    """
    stable_pvals = merged_df[~merged_df['is_transition']]['pvalue']
    transition_pvals = merged_df[merged_df['is_transition']]['pvalue']
    
    n_stable = len(stable_pvals)
    n_transition = len(transition_pvals)
    
    count_stable = len(stable_pvals[stable_pvals < 0.05])
    count_transition = len(transition_pvals[transition_pvals < 0.05])
    
    prop_stable = count_stable / n_stable
    prop_transition = count_transition / n_transition
    
    z_stat, p_value = proportions_ztest(
        count=[count_stable, count_transition],
        nobs=[n_stable, n_transition]
    )
    
    ci_lower, ci_upper = confint_proportions_2indep(
        count1=count_stable,
        nobs1=n_stable,
        count2=count_transition,
        nobs2=n_transition
    )
    
    h = cohen_h(prop_stable, prop_transition)
    
    print(f"\n{pair_name}")
    print(f"Stable: {count_stable}/{n_stable} = {prop_stable:.1%}")
    print(f"Transition: {count_transition}/{n_transition} = {prop_transition:.1%}")
    print(f"z-statistic: {z_stat:.3f}")
    print(f"p-value: {p_value:.6f}")
    print(f"95% CI: [{ci_lower:.3f}, {ci_upper:.3f}]")
    print(f"Cohen's h: {h:.3f}")

# test formation period sensitivity
def beta_period_comparison(ticker1, ticker2, test_periods, reference_period):
    """
    Compare beta (hedge ratio) across 2 time periods.
  
    :param ticker1: first stock name
    :param ticker2: second stock name
    :param test_periods: dictionary of test time periods (key = name, value = tuple of start/end dates)
    :param reference_period: tuple of start and end dates for reference vallues
    :return: pandas Dataframe of beta statistics across different periods
    """

    ref_result = calc_beta_period(ticker1, ticker2, reference_period[0], reference_period[1])
    beta_ref = ref_result['beta']

    results = []
    
    for period_name, (start, end) in test_periods.items():
        period_result = calc_beta_period(ticker1, ticker2, start, end)
        beta_form = period_result['beta']
        
        
        drift_pct = ((beta_ref - beta_form) / beta_form) * 100
        abs_diff = abs(beta_ref - beta_form)
        
        results.append({
            'Period': period_name,
            'Period_Beta': beta_form,
            'Reference_Beta': beta_ref,
            'Drift_Pct': drift_pct,
            'Abs_Diff': abs_diff,
            'N_Obs': period_result['n_obs'],
            'R_Squared': period_result['r_squared']
        })
    
    return pd.DataFrame(results)

def calc_rolling_beta_alpha(stock1, stock2, window=60):
    """
    Calculate rolling beta and alpha using OLS in sliding windows.
 
    :param stock1: first stock name
    :param stock2: second stock name
    :param window: time window for rolling calculation
    """
    df = pd.DataFrame({'y': stock1, 'x': stock2}).dropna()
    
    betas = []
    alphas = []
    dates = []
    
    for i in range(window, len(df)):
        window_data = df.iloc[i-window:i]
        X = sm.add_constant(window_data['x'])
        model = sm.OLS(window_data['y'], X).fit()
        
        alphas.append(model.params.iloc[0])
        betas.append(model.params.iloc[1])
        dates.append(df.index[i])
    
    return pd.Series(betas, index=dates), pd.Series(alphas, index=dates)

def kalman_filter_beta(y, x, delta=1e-5, initial_beta=None, initial_alpha=None):
    """
    Calculate rolling beta (hedge ratio) using Kalman filter.

    :param y: pandas Series of stock prices
    :param x: pandas Series of stock prices
    :param delta: float of how quickly coefficients can change
    :param initial_beta: optional initial beta estimate (if None, uses OLS on first 60 days)
    :param initial_alpha: optional initial alpha estimate (if None, uses OLS on first 60 days)
    :return: tuple of time-varied coefficients
    """
    if initial_beta is None or initial_alpha is None:
        warmup = min(60, len(x) // 4)
        beta_result = calc_beta(y.iloc[:warmup], x.iloc[:warmup])
        initial_beta = beta_result['beta']
        initial_alpha = beta_result['alpha']
    
    obs_mat = np.vstack([x, np.ones(len(x))]).T
    trans_cov = delta / (1 - delta) * np.eye(2) 
    obs_cov = 1.0 
    
    state_mean = np.array([initial_beta, initial_alpha])
    state_cov = np.eye(2)
    
    beta, alpha = [], []
    for t in range(len(y)):
        state_cov += trans_cov
        h_t = obs_mat[t].reshape(1, 2)
        y_hat = h_t @ state_mean
        innovation = y.iloc[t] - y_hat
        
        s_t = h_t @ state_cov @ h_t.T + obs_cov
        k_t = state_cov @ h_t.T / s_t
        
        state_mean += (k_t.flatten() * innovation)
        state_cov -= k_t @ h_t @ state_cov
        
        beta.append(state_mean[0])
        alpha.append(state_mean[1])
        
    return pd.Series(beta, index=y.index), pd.Series(alpha, index=y.index)

# Calculate a dynamic spread
def get_rolling_spread(y, x, window=60):
    """
    Get stock spread across rolling window.

    :param y: pandas Series of stock prices
    :param x: pandas Series of stock prices
    :param window: rolling window size
    :return: pandas Series of dynamic spread
    """
    beta = y.rolling(window).cov(x) / x.rolling(window).var()
    
    alpha = y.rolling(window).mean() - (beta * x.rolling(window).mean())

    spread = y - (beta * x + alpha)
    return spread

def validate_beta_strategy_oos(ticker1, ticker2, window=60, test_size=252):
    """
    Validate adaptive beta strategy with out-of-sample testing.
    
    :param ticker1: first stock ticker
    :param ticker2: second stock ticker
    :param window: rolling window for adaptive beta
    :param test_size: number of days for out-of-sample test
    :return: dict with in-sample and out-of-sample results
    """
    stock1, stock2 = get_pair_data(ticker1, ticker2)
    
    train_size = len(stock1) - test_size
    train1, train2 = stock1[:train_size], stock2[:train_size]
    test1, test2 = stock1[train_size:], stock2[train_size:]
    
    beta_static = calc_beta(train1, train2)['beta']
    alpha_static = train1.mean() - beta_static * train2.mean()
    spread_static_train = train1 - (alpha_static + beta_static * train2)
    
    beta_adapt_train, alpha_adapt_train = calc_rolling_beta_alpha(
        train1, train2, window=window
    )
    spread_adapt_train = train1 - (alpha_adapt_train + beta_adapt_train * train2)
    
    spread_static_test = test1 - (alpha_static + beta_static * test2)
    
    beta_adapt_test = []
    alpha_adapt_test = []
    
    for i in range(len(test1)):
        hist1 = pd.concat([train1, test1[:i+1]])
        hist2 = pd.concat([train2, test2[:i+1]])
        
        recent_beta = calc_beta(
            hist1[-window:], 
            hist2[-window:]
        )
        beta_adapt_test.append(recent_beta['beta'])
        alpha_adapt_test.append(recent_beta['alpha'])
    
    spread_adapt_test = test1 - (
        pd.Series(alpha_adapt_test, index=test1.index) + 
        pd.Series(beta_adapt_test, index=test1.index) * test2
    )
    
    return {
        'in_sample': {
            'static_hl': calc_half_life(spread_static_train),
            'adaptive_hl': calc_half_life(spread_adapt_train.dropna()),
            'static_adf_p': adfuller(spread_static_train.dropna())[1],
            'adaptive_adf_p': adfuller(spread_adapt_train.dropna())[1],
            'n_obs': len(train1)
        },
        'out_of_sample': {
            'static_hl': calc_half_life(spread_static_test),
            'adaptive_hl': calc_half_life(spread_adapt_test),
            'static_adf_p': adfuller(spread_static_test.dropna())[1],
            'adaptive_adf_p': adfuller(spread_adapt_test.dropna())[1],
            'n_obs': len(test1)
        }
    }

