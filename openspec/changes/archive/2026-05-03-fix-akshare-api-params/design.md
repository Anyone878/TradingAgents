## Context

The project uses akshare as a data vendor for A-share financial data. Four functions in `akshare_fundamentals.py` and `akshare_news.py` call akshare APIs that have changed their signatures in the installed version. The three financial-statement APIs (`stock_zcfz_em`, `stock_xjll_em`, `stock_lrb_em`) now take a `date` parameter (e.g., `"20240331"`) instead of `symbol`, returning market-wide data that must be filtered by stock code. The insider-transactions API (`stock_ggcg_em`) still accepts `symbol` but treats it as a category filter (default `"全部"` for all), not a stock code — passing `"000001"` causes a `KeyError`.

## Goals / Non-Goals

**Goals:**
- Make all 4 failing integration tests pass
- Maintain the same public function signatures (`get_balance_sheet`, `get_cashflow`, `get_income_statement`, `get_insider_transactions`)
- Preserve output format (header + CSV string) and look-ahead bias prevention via `curr_date`
- Use the current akshare API correctly without pinning a specific version

**Non-Goals:**
- Adding new akshare API wrappers
- Changing the vendor interface or registration system
- Performance optimization of the financial data fetching

## Decisions

### Decision 1: Fetch market-wide data then filter by stock code for financial statements

For `stock_zcfz_em`, `stock_xjll_em`, `stock_lrb_em`: these now take a `date` parameter and return data for ALL stocks in a reporting period. We will derive the report date from `curr_date` (or use the most recent period), fetch the market-wide data, and filter by stock code column.

**Alternatives considered:**
- Pinning an older akshare version: rejected — prevents upgrades and misses bug fixes
- Using a different akshare function that accepts symbol: checked — no per-stock alternative exists in the current API

**Rationale:** Market-wide fetch + filter is the standard pattern in akshare documentation. The data volumes are manageable (a few thousand rows per period).

### Decision 2: Use `symbol="全部"` for insider transactions and filter locally

For `stock_ggcg_em`: fetch all insider transactions and filter by stock code in the returned DataFrame. The function's `symbol` parameter is a category/classification filter, not a stock code.

**Alternatives considered:**
- Passing the stock code directly: rejected — causes `KeyError`
- Using a different API: checked — `stock_ggcg_em` is the standard API for this data

### Decision 3: Report date derivation strategy

When `curr_date` is provided, derive the reporting period date string (e.g., `"20240331"`, `"20231231"`) from it. Try recent quarter-end dates in reverse chronological order until data is found.

**Rationale:** The akshare financial-statement APIs require a specific report-period date string. We don't know in advance which periods have data, so trying the most recent quarter-ends is pragmatic.

## Risks / Trade-offs

- **[Larger data payloads]** Fetching market-wide data uses more memory than per-stock queries → Acceptable since data is short-lived (per function call) and the DataFrame is small
- **[Multiple API calls for date probing]** May need to try several quarter-end dates → Limited to 2-3 attempts; cached by akshare internally
- **[API may change again]** akshare is actively maintained → Our retry logic and error handling already mitigate transient issues; spec remains stable
