## Purpose

Provides AKShare as an alternative data source vendor for A-share (Chinese stock market) data retrieval, enabling the system to fetch OHLCV prices, technical indicators, fundamentals, financial statements, news, and insider transactions from AKShare APIs. This capability parallels the existing yfinance vendor but targets Chinese market data with appropriate ticker normalization and data filtering to prevent look-ahead bias.

## Requirements

### Requirement: AKShare OHLCV stock data retrieval
The system SHALL provide a `get_stock_data(symbol, start_date, end_date)` function via the `akshare` vendor that returns A-share daily OHLCV data as a CSV-formatted string with a header containing symbol, date range, record count, and retrieval timestamp. The function SHALL use AKShare's `stock_zh_a_hist` interface with forward-adjusted (`qfq`) prices. Column names in the output SHALL be normalized to match the project's standard: `Date`, `Open`, `High`, `Low`, `Close`, `Volume` (and optionally `Adj Close`).

#### Scenario: Retrieve daily OHLCV data for a valid A-share ticker
- **WHEN** `get_stock_data` is called with symbol `"000001"`, start_date `"2024-01-01"`, end_date `"2024-06-01"`
- **THEN** the function returns a non-empty string starting with `# Stock data for` header, followed by CSV rows containing Date, Open, High, Low, Close, Volume columns, with all dates within the requested range

#### Scenario: Retrieve data for a ticker with exchange suffix
- **WHEN** `get_stock_data` is called with symbol `"600519.SS"`
- **THEN** the function strips the exchange suffix, passes `"600519"` to AKShare, and returns valid OHLCV data

#### Scenario: Invalid or non-existent ticker
- **WHEN** `get_stock_data` is called with a ticker that has no data in the given date range
- **THEN** the function returns a descriptive error message string (e.g., `"No data found for symbol..."`)

### Requirement: AKShare technical indicators via stockstats
The system SHALL provide a `get_indicators(symbol, indicator, curr_date, look_back_days)` function via the `akshare` vendor that calculates technical indicators using the stockstats library on OHLCV data fetched from AKShare. The function SHALL support the same indicator names as the yfinance vendor (`close_50_sma`, `close_200_sma`, `close_10_ema`, `macd`, `macds`, `macdh`, `rsi`, `boll`, `boll_ub`, `boll_lb`, `atr`, `vwma`, `mfi`). The output format SHALL be identical to the yfinance vendor's output (date-value pairs with indicator description).

#### Scenario: Calculate RSI indicator for an A-share stock
- **WHEN** `get_indicators` is called with symbol `"000001"`, indicator `"rsi"`, curr_date `"2024-06-01"`, look_back_days `30`
- **THEN** the function returns a string containing `## rsi values from ...` header, date-value pairs for each trading day in the look-back window, and the RSI indicator description

#### Scenario: Unsupported indicator name
- **WHEN** `get_indicators` is called with an indicator name not in the supported list
- **THEN** the function raises a `ValueError` with a message listing supported indicators

### Requirement: AKShare company fundamentals
The system SHALL provide a `get_fundamentals(ticker, curr_date)` function via the `akshare` vendor that returns a formatted string containing A-share company fundamental data including company name, sector, industry, market cap, PE ratio, EPS, and other key financial metrics. The function SHALL use AKShare's `stock_individual_info_em` and `stock_financial_analysis_indicator` interfaces.

#### Scenario: Retrieve fundamentals for a valid A-share ticker
- **WHEN** `get_fundamentals` is called with ticker `"000001"` and curr_date `"2024-06-01"`
- **THEN** the function returns a non-empty string starting with `# Company Fundamentals for` header, containing key-value pairs of fundamental metrics (Name, Sector, Market Cap, PE Ratio, etc.)

#### Scenario: Fundamentals data filtered by date
- **WHEN** `get_fundamentals` is called with a `curr_date` that precedes the latest reporting period
- **THEN** the function SHALL exclude financial data from periods after `curr_date` to prevent look-ahead bias

### Requirement: AKShare balance sheet data
The system SHALL provide a `get_balance_sheet(ticker, freq, curr_date)` function via the `akshare` vendor that returns A-share balance sheet data as a CSV-formatted string. The function SHALL use AKShare's `stock_zcfz_em` interface with a `date` parameter (reporting period date string, e.g. `"20240331"`). The function SHALL derive candidate report-period dates from `curr_date` and try them in reverse chronological order until data is found. The returned market-wide DataFrame SHALL be filtered by stock code to isolate the requested company's data. Data SHALL be filtered to exclude reports with fiscal periods ending after `curr_date`.

#### Scenario: Retrieve quarterly balance sheet
- **WHEN** `get_balance_sheet` is called with ticker `"000001"`, freq `"quarterly"`, curr_date `"2024-06-01"`
- **THEN** the function returns a non-empty CSV string with balance sheet items for stock 000001, filtered to reports on or before the given date

#### Scenario: Retrieve annual balance sheet
- **WHEN** `get_balance_sheet` is called with freq `"annual"`
- **THEN** the function returns annual balance sheet data for the requested stock

### Requirement: AKShare cash flow data
The system SHALL provide a `get_cashflow(ticker, freq, curr_date)` function via the `akshare` vendor that returns A-share cash flow statement data as a CSV-formatted string. The function SHALL use AKShare's `stock_xjll_em` interface with a `date` parameter. The function SHALL derive candidate report-period dates from `curr_date` and try them in reverse chronological order until data is found. The returned market-wide DataFrame SHALL be filtered by stock code. Data SHALL be filtered by `curr_date` to prevent look-ahead bias.

#### Scenario: Retrieve quarterly cash flow
- **WHEN** `get_cashflow` is called with ticker `"000001"`, freq `"quarterly"`, curr_date `"2024-06-01"`
- **THEN** the function returns a non-empty CSV string with cash flow items for stock 000001, filtered to reports on or before the given date

### Requirement: AKShare income statement data
The system SHALL provide a `get_income_statement(ticker, freq, curr_date)` function via the `akshare` vendor that returns A-share income statement data as a CSV-formatted string. The function SHALL use AKShare's `stock_lrb_em` interface with a `date` parameter. The function SHALL derive candidate report-period dates from `curr_date` and try them in reverse chronological order until data is found. The returned market-wide DataFrame SHALL be filtered by stock code. Data SHALL be filtered by `curr_date` to prevent look-ahead bias.

#### Scenario: Retrieve quarterly income statement
- **WHEN** `get_income_statement` is called with ticker `"000001"`, freq `"quarterly"`, curr_date `"2024-06-01"`
- **THEN** the function returns a non-empty CSV string with income statement items for stock 000001, filtered to reports on or before the given date

### Requirement: AKShare stock-specific news
The system SHALL provide a `get_news(ticker, start_date, end_date)` function via the `akshare` vendor that returns A-share stock-specific news articles as a formatted string. The function SHALL use AKShare's `stock_news_em` interface. Each article SHALL include title, summary/content, source, and publication date.

#### Scenario: Retrieve news for a valid A-share ticker
- **WHEN** `get_news` is called with ticker `"000001"`, start_date `"2024-05-01"`, end_date `"2024-06-01"`
- **THEN** the function returns a non-empty string with `## ... News, from ... to ...:` header, containing one or more news articles with title, source, and content

#### Scenario: No news available for the ticker or date range
- **WHEN** `get_news` is called with a ticker or date range that yields no results
- **THEN** the function returns a descriptive message (e.g., `"No news found for..."`)

### Requirement: AKShare global/macro news
The system SHALL provide a `get_global_news(curr_date, look_back_days, limit)` function via the `akshare` vendor that returns global financial news as a formatted string. The function SHALL use AKShare's `stock_info_global_em` or equivalent interface.

#### Scenario: Retrieve global news
- **WHEN** `get_global_news` is called with curr_date `"2024-06-01"`, look_back_days `7`, limit `10`
- **THEN** the function returns a non-empty string with `## Global Market News, from ... to ...:` header, containing global financial news articles

### Requirement: AKShare insider transactions
The system SHALL provide a `get_insider_transactions(ticker)` function via the `akshare` vendor that returns A-share executive/insider shareholding change data as a CSV-formatted string. The function SHALL use AKShare's `stock_ggcg_em` interface with `symbol="全部"` to fetch all records, then filter the result by the requested stock code.

#### Scenario: Retrieve insider transactions for a valid ticker
- **WHEN** `get_insider_transactions` is called with ticker `"000001"`
- **THEN** the function returns a non-empty string starting with `# Insider Transactions data for` header, containing insider transaction records in CSV format filtered for stock 000001

#### Scenario: No insider transaction data available
- **WHEN** `get_insider_transactions` is called with a ticker that has no insider transaction data
- **THEN** the function returns a descriptive message (e.g., `"No insider transactions data found for..."`)

### Requirement: A-share ticker format normalization
The system SHALL provide a `normalize_a_share_ticker(ticker)` function in `akshare_common.py` that converts various ticker formats to the plain 6-digit code required by AKShare APIs. The function SHALL handle: plain digits (`"000001"`), yfinance-style suffixed codes (`"000001.SZ"`, `"600519.SS"`), and SHALL raise `ValueError` for invalid tickers.

#### Scenario: Plain digit ticker
- **WHEN** `normalize_a_share_ticker` is called with `"000001"`
- **THEN** it returns `"000001"` unchanged

#### Scenario: YFinance-style suffixed ticker
- **WHEN** `normalize_a_share_ticker` is called with `"000001.SZ"`
- **THEN** it returns `"000001"`

#### Scenario: Invalid ticker format
- **WHEN** `normalize_a_share_ticker` is called with an empty string or non-string value
- **THEN** it raises `ValueError`

### Requirement: AKShare vendor registration in interface
The system SHALL register `"akshare"` as a vendor in `interface.py` by adding `"akshare"` to the `VENDOR_LIST` and adding `"akshare"` keys to all 9 method entries in `VENDOR_METHODS`. The existing yfinance and alpha_vantage entries SHALL NOT be modified.

#### Scenario: AKShare appears in VENDOR_LIST
- **WHEN** the `VENDOR_LIST` is inspected
- **THEN** it contains `"yfinance"`, `"alpha_vantage"`, and `"akshare"`

#### Scenario: AKShare implementations registered for all 9 methods
- **WHEN** `VENDOR_METHODS[method]["akshare"]` is inspected for each of the 9 methods (`get_stock_data`, `get_indicators`, `get_fundamentals`, `get_balance_sheet`, `get_cashflow`, `get_income_statement`, `get_news`, `get_global_news`, `get_insider_transactions`)
- **THEN** each returns a callable function

#### Scenario: Existing vendor entries unchanged
- **WHEN** the `VENDOR_METHODS` entries for `"yfinance"` and `"alpha_vantage"` are compared to their pre-change state
- **THEN** all existing entries are identical (no modifications to yfinance or alpha_vantage implementations)

### Requirement: AKShare option in default configuration
The system SHALL add `"akshare"` as a documented option in the `data_vendors` configuration comments in `default_config.py`. The default value SHALL remain `"yfinance"` for all categories.

#### Scenario: AKShare appears as a configuration option
- **WHEN** `default_config.py` is inspected
- **THEN** the `data_vendors` section comments list `akshare` as an available option alongside `alpha_vantage` and `yfinance`

### Requirement: AKShare OHLCV data caching
The system SHALL cache A-share OHLCV data fetched via AKShare to the configured `data_cache_dir`. Cache files SHALL be named `{symbol}-AKShare-data-{start}-{end}.csv` to avoid collision with yfinance cache files. On subsequent calls, cached data SHALL be reused if available.

#### Scenario: Cache file created after first fetch
- **WHEN** OHLCV data is fetched for symbol `"000001"` for the first time
- **THEN** a cache file `000001-AKShare-data-{start}-{end}.csv` is created in `data_cache_dir`

#### Scenario: Cached data reused on subsequent call
- **WHEN** OHLCV data is requested for the same symbol and date range again
- **THEN** the function reads from the cache file instead of making another AKShare API call

### Requirement: AKShare integration tests
The system SHALL include integration tests in `tests/test_akshare_data_source.py` that verify each of the 9 AKShare vendor methods works correctly with real A-share tickers. All tests SHALL be marked with `@pytest.mark.integration`. Tests SHALL verify that returned data is non-empty and has the expected format.

#### Scenario: Integration test for get_stock_data
- **WHEN** `pytest -m integration tests/test_akshare_data_source.py` is run
- **THEN** the test for `get_stock_data` passes, confirming the function returns valid OHLCV data for an A-share ticker

#### Scenario: Integration test for all 9 methods
- **WHEN** the full integration test suite is run
- **THEN** all 9 test functions pass, confirming each method returns non-empty data in the expected format
