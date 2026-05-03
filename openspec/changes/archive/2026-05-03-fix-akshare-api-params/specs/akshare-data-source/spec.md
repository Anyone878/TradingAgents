## MODIFIED Requirements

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

### Requirement: AKShare insider transactions
The system SHALL provide a `get_insider_transactions(ticker)` function via the `akshare` vendor that returns A-share executive/insider shareholding change data as a CSV-formatted string. The function SHALL use AKShare's `stock_ggcg_em` interface with `symbol="全部"` to fetch all records, then filter the result by the requested stock code.

#### Scenario: Retrieve insider transactions for a valid ticker
- **WHEN** `get_insider_transactions` is called with ticker `"000001"`
- **THEN** the function returns a non-empty string starting with `# Insider Transactions data for` header, containing insider transaction records in CSV format filtered for stock 000001

#### Scenario: No insider transaction data available
- **WHEN** `get_insider_transactions` is called with a ticker that has no insider transaction data
- **THEN** the function returns a descriptive message (e.g., `"No insider transactions data found for..."`)
