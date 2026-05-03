## Why

Four integration tests are failing because akshare has changed the signatures of three financial-statement APIs (`stock_zcfz_em`, `stock_xjll_em`, `stock_lrb_em`) to accept a `date` parameter instead of `symbol`, and the `stock_ggcg_em` insider-transactions API raises a `KeyError` when passed a plain stock code like `"000001"`. These breakages prevent any balance-sheet, cash-flow, income-statement, or insider-transaction data from being retrieved for A-share tickers.

## What Changes

- Update `get_balance_sheet` to call `ak.stock_zcfz_em(date=...)` instead of `ak.stock_zcfz_em(symbol=...)`, then filter the returned market-wide DataFrame by stock code
- Update `get_cashflow` to call `ak.stock_xjll_em(date=...)` instead of `ak.stock_xjll_em(symbol=...)`, then filter the returned market-wide DataFrame by stock code
- Update `get_income_statement` to call `ak.stock_lrb_em(date=...)` instead of `ak.stock_lrb_em(symbol=...)`, then filter the returned market-wide DataFrame by stock code
- Update `get_insider_transactions` to fix the `stock_ggcg_em` call — fetch all records (`symbol="全部"`) and filter by stock code, or use the correct parameter format
- Update corresponding integration tests if assertions need adjustment

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `akshare-data-source`: Update the implementation of `get_balance_sheet`, `get_cashflow`, `get_income_statement`, and `get_insider_transactions` to match current akshare API signatures. The requirements (output format, look-ahead bias prevention, error handling) remain the same; only the API call and data-filtering logic changes.

## Impact

- **Source files**: `tradingagents/dataflows/akshare_fundamentals.py`, `tradingagents/dataflows/akshare_news.py`
- **Test files**: `tests/test_akshare_data_source.py` (may need minor assertion adjustments)
- **Dependencies**: akshare (already installed; no version change needed)
- **APIs**: `stock_zcfz_em`, `stock_xjll_em`, `stock_lrb_em`, `stock_ggcg_em` — call signatures updated to match current akshare version
- **No breaking changes** to the public interface of our functions (same parameters, same return format)
