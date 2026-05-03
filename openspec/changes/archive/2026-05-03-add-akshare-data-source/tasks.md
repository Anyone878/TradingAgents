## 1. Common Infrastructure

- [x] 1.1 Create `tradingagents/dataflows/akshare_common.py` with `normalize_a_share_ticker(ticker)` function that strips exchange suffixes (`.SZ`, `.SS`, `.SH`) from A-share tickers and returns plain 6-digit codes; raise `ValueError` for invalid input
- [x] 1.2 Add `akshare_retry(func, max_retries=3, base_delay=2.0)` decorator in `akshare_common.py` with exponential backoff for network errors and rate limiting
- [x] 1.3 Add `load_ohlcv_akshare(symbol, curr_date)` function in `akshare_common.py` that fetches 5-year OHLCV data via `ak.stock_zh_a_hist`, caches to `{symbol}-AKShare-data-{start}-{end}.csv` in `data_cache_dir`, filters rows after `curr_date`, and returns a clean DataFrame with columns `Date`, `Open`, `High`, `Low`, `Close`, `Volume`

## 2. Stock Data (OHLCV)

- [x] 2.1 Create `tradingagents/dataflows/akshare_data.py` with `get_stock_data(symbol, start_date, end_date)` function using `ak.stock_zh_a_hist`; normalize ticker via `normalize_a_share_ticker`; map AKShare column names to project standard (`日期→Date`, `开盘→Open`, `最高→High`, `最低→Low`, `收盘→Close`, `成交量→Volume`); return header + CSV string format matching yfinance vendor output

## 3. Technical Indicators

- [x] 3.1 Create `tradingagents/dataflows/akshare_indicator.py` with `get_indicators(symbol, indicator, curr_date, look_back_days)` function; use `load_ohlcv_akshare` to fetch OHLCV data, then apply `stockstats.wrap()` to calculate indicators; support same indicator list as yfinance (`close_50_sma`, `close_200_sma`, `close_10_ema`, `macd`, `macds`, `macdh`, `rsi`, `boll`, `boll_ub`, `boll_lb`, `atr`, `vwma`, `mfi`); output format identical to `get_stock_stats_indicators_window`

## 4. Fundamentals & Financial Statements

- [x] 4.1 Create `tradingagents/dataflows/akshare_fundamentals.py` with `get_fundamentals(ticker, curr_date)` using `ak.stock_individual_info_em` for company info and `ak.stock_financial_analysis_indicator` for key financial metrics; return `# Company Fundamentals for` header + key-value pairs format
- [x] 4.2 Add `get_balance_sheet(ticker, freq, curr_date)` using `ak.stock_zcfz_em`; filter reports by `报告期 ≤ curr_date`; return header + CSV string
- [x] 4.3 Add `get_cashflow(ticker, freq, curr_date)` using `ak.stock_xjll_em`; filter reports by `报告期 ≤ curr_date`; return header + CSV string
- [x] 4.4 Add `get_income_statement(ticker, freq, curr_date)` using `ak.stock_lrb_em`; filter reports by `报告期 ≤ curr_date`; return header + CSV string

## 5. News & Insider Data

- [x] 5.1 Create `tradingagents/dataflows/akshare_news.py` with `get_news(ticker, start_date, end_date)` using `ak.stock_news_em`; format output as `## {ticker} News, from ... to ...:` with title, source, summary per article
- [x] 5.2 Add `get_global_news(curr_date, look_back_days, limit)` using `ak.stock_info_global_em`; format output as `## Global Market News, from ... to ...:` with article details
- [x] 5.3 Add `get_insider_transactions(ticker)` using `ak.stock_ggcg_em`; return `# Insider Transactions data for` header + CSV string

## 6. Vendor Registration

- [x] 6.1 Update `tradingagents/dataflows/interface.py`: add imports from all 4 akshare modules (`akshare_data`, `akshare_indicator`, `akshare_fundamentals`, `akshare_news`); add `"akshare"` to `VENDOR_LIST`; add `"akshare"` key to all 9 entries in `VENDOR_METHODS` mapping to the new functions
- [x] 6.2 Update `tradingagents/default_config.py`: add `akshare` to the inline comments in `data_vendors` dict (e.g., `# Options: alpha_vantage, yfinance, akshare`); keep default values as `"yfinance"`

## 7. Integration Tests

- [x] 7.1 Create `tests/test_akshare_data_source.py` with test functions for `get_stock_data` (verify OHLCV CSV format with ticker `000001`)
- [x] 7.2 Add test for `get_indicators` (verify RSI output format with ticker `000001`)
- [x] 7.3 Add test for `get_fundamentals` (verify header and key-value pairs with ticker `000001`)
- [x] 7.4 Add tests for `get_balance_sheet`, `get_cashflow`, `get_income_statement` (verify CSV output with ticker `000001`, quarterly freq)
- [x] 7.5 Add tests for `get_news` (verify news format with ticker `000001`) and `get_global_news` (verify global news format)
- [x] 7.6 Add test for `get_insider_transactions` (verify CSV format with ticker `000001`)
- [x] 7.7 Add test for `normalize_a_share_ticker` (plain digits, suffixed, invalid input) — marked as `@pytest.mark.unit`
- [x] 7.8 Mark all network-dependent tests with `@pytest.mark.integration`; verify test discovery with `pytest --collect-only tests/test_akshare_data_source.py`
