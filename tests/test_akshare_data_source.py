import pytest
from tradingagents.dataflows.akshare_common import normalize_a_share_ticker
from tradingagents.dataflows.akshare_data import get_stock_data
from tradingagents.dataflows.akshare_indicator import get_indicators
from tradingagents.dataflows.akshare_fundamentals import (
    get_fundamentals,
    get_balance_sheet,
    get_cashflow,
    get_income_statement,
)
from tradingagents.dataflows.akshare_news import (
    get_news,
    get_global_news,
    get_insider_transactions,
)


@pytest.mark.integration
def test_get_stock_data():
    result = get_stock_data("000001", "2024-01-01", "2024-06-01")
    assert isinstance(result, str)
    assert "# Stock data for 000001" in result
    assert "Date" in result
    assert "Open" in result
    assert "High" in result
    assert "Low" in result
    assert "Close" in result
    assert "Volume" in result


@pytest.mark.integration
def test_get_indicators():
    result = get_indicators("000001", "rsi", "2024-06-01", 30)
    assert isinstance(result, str)
    assert "## rsi values from" in result
    assert "RSI:" in result


@pytest.mark.integration
def test_get_fundamentals():
    result = get_fundamentals("000001", "2024-06-01")
    assert isinstance(result, str)
    assert "# Company Fundamentals for 000001" in result


@pytest.mark.integration
def test_get_balance_sheet():
    result = get_balance_sheet("000001", "quarterly", "2024-06-01")
    assert isinstance(result, str)
    assert "# Balance Sheet data for 000001" in result


@pytest.mark.integration
def test_get_cashflow():
    result = get_cashflow("000001", "quarterly", "2024-06-01")
    assert isinstance(result, str)
    assert "# Cash Flow data for 000001" in result


@pytest.mark.integration
def test_get_income_statement():
    result = get_income_statement("000001", "quarterly", "2024-06-01")
    assert isinstance(result, str)
    assert "# Income Statement data for 000001" in result


@pytest.mark.integration
def test_get_news():
    result = get_news("000001", "2024-05-01", "2024-06-01")
    assert isinstance(result, str)


@pytest.mark.integration
def test_get_global_news():
    result = get_global_news("2024-06-01", 7, 10)
    assert isinstance(result, str)
    assert "Global Market News" in result


@pytest.mark.integration
def test_get_insider_transactions():
    result = get_insider_transactions("000001")
    assert isinstance(result, str)
    assert "# Insider Transactions data for 000001" in result or "No insider transactions" in result


@pytest.mark.unit
def test_normalize_a_share_ticker_plain():
    assert normalize_a_share_ticker("000001") == "000001"


@pytest.mark.unit
def test_normalize_a_share_ticker_suffixed():
    assert normalize_a_share_ticker("000001.SZ") == "000001"
    assert normalize_a_share_ticker("600519.SS") == "600519"
    assert normalize_a_share_ticker("600519.SH") == "600519"


@pytest.mark.unit
def test_normalize_a_share_ticker_invalid():
    with pytest.raises(ValueError):
        normalize_a_share_ticker("")
    with pytest.raises(ValueError):
        normalize_a_share_ticker("12345")
    with pytest.raises(ValueError):
        normalize_a_share_ticker(123)
    with pytest.raises(ValueError):
        normalize_a_share_ticker("abc123")


@pytest.mark.unit
def test_get_indicators_unsupported():
    with pytest.raises(ValueError):
        get_indicators("000001", "invalid_ind", "2024-06-01", 30)


@pytest.mark.integration
def test_get_stock_data_suffixed_ticker():
    result = get_stock_data("000001.SZ", "2024-01-01", "2024-06-01")
    assert isinstance(result, str)
    assert "# Stock data for 000001" in result
    assert "Date" in result
