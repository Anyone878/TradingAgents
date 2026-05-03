import re
import time
import logging
import os
import pandas as pd
import akshare as ak
from .config import get_config
from .utils import safe_ticker_component
from .stockstats_utils import _clean_dataframe

logger = logging.getLogger(__name__)


def normalize_a_share_ticker(ticker: str) -> str:
    if not isinstance(ticker, str) or not ticker.strip():
        raise ValueError(f"ticker must be a non-empty string, got {ticker!r}")
    ticker = ticker.strip()
    if "." in ticker:
        ticker = ticker.split(".")[0]
    if not re.fullmatch(r"\d{6}", ticker):
        raise ValueError(
            f"invalid A-share ticker: {ticker!r}, expected 6-digit code (e.g. '000001')"
        )
    return ticker


def akshare_retry(func, max_retries=3, base_delay=2.0):
    for attempt in range(max_retries + 1):
        try:
            return func()
        except Exception as e:
            if attempt < max_retries:
                delay = base_delay * (2 ** attempt)
                logger.warning(
                    f"AKShare request failed ({e}), retrying in {delay:.0f}s "
                    f"(attempt {attempt + 1}/{max_retries})"
                )
                time.sleep(delay)
            else:
                raise


def load_ohlcv_akshare(symbol: str, curr_date: str) -> pd.DataFrame:
    raw_symbol = normalize_a_share_ticker(symbol)
    safe_symbol = safe_ticker_component(raw_symbol)

    config = get_config()
    curr_date_dt = pd.to_datetime(curr_date)

    today_date = pd.Timestamp.today()
    start_date = today_date - pd.DateOffset(years=5)
    start_str = start_date.strftime("%Y-%m-%d")
    end_str = today_date.strftime("%Y-%m-%d")

    os.makedirs(config["data_cache_dir"], exist_ok=True)
    data_file = os.path.join(
        config["data_cache_dir"],
        f"{safe_symbol}-AKShare-data-{start_str}-{end_str}.csv",
    )

    if os.path.exists(data_file):
        data = pd.read_csv(data_file, on_bad_lines="skip", encoding="utf-8")
    else:
        data = akshare_retry(
            lambda: ak.stock_zh_a_hist(
                symbol=raw_symbol,
                period="daily",
                start_date=start_str.replace("-", ""),
                end_date=end_str.replace("-", ""),
                adjust="qfq",
            )
        )
        data = data.rename(columns={
            "日期": "Date",
            "开盘": "Open",
            "最高": "High",
            "最低": "Low",
            "收盘": "Close",
            "成交量": "Volume",
        })
        data = data[["Date", "Open", "High", "Low", "Close", "Volume"]]
        data.to_csv(data_file, index=False, encoding="utf-8")

    data = _clean_dataframe(data)
    data = data[data["Date"] <= curr_date_dt]

    return data
