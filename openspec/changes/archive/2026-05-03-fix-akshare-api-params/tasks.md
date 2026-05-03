## 1. Helper utility

- [x] 1.1 Add a `_get_report_dates(curr_date)` helper function to `akshare_fundamentals.py` that generates candidate quarter-end date strings (e.g. `"20240331"`, `"20231231"`) in reverse chronological order from `curr_date`, returning a list of strings to try with `stock_zcfz_em`, `stock_xjll_em`, `stock_lrb_em`
- [x] 1.2 Add a `_fetch_financial_data(ak_func, ticker, curr_date)` helper that iterates over candidate dates, calls the akshare function with `date=`, filters the market-wide DataFrame by stock code column, and returns the filtered DataFrame or None

## 2. Fix financial statement functions

- [x] 2.1 Rewrite `get_balance_sheet` in `akshare_fundamentals.py` to use `_fetch_financial_data` with `ak.stock_zcfz_em`, replacing `ak.stock_zcfz_em(symbol=raw_symbol)` with the new date-based approach
- [x] 2.2 Rewrite `get_cashflow` in `akshare_fundamentals.py` to use `_fetch_financial_data` with `ak.stock_xjll_em`, replacing `ak.stock_xjll_em(symbol=raw_symbol)`
- [x] 2.3 Rewrite `get_income_statement` in `akshare_fundamentals.py` to use `_fetch_financial_data` with `ak.stock_lrb_em`, replacing `ak.stock_lrb_em(symbol=raw_symbol)`

## 3. Fix insider transactions

- [x] 3.1 Rewrite `get_insider_transactions` in `akshare_news.py` to call `ak.stock_ggcg_em(symbol="全部")` and filter the result by stock code column instead of passing the stock code directly as `symbol`

## 4. Verify

- [x] 4.1 Run `uv run pytest tests/test_akshare_data_source.py -v` and confirm all 12 tests pass (including the 4 previously failing integration tests)
- [x] 4.2 Run `uv run pytest` and confirm all 122 tests pass with 0 failures
