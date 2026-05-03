from typing import Annotated
from datetime import datetime
import pandas as pd
import akshare as ak

from .akshare_common import normalize_a_share_ticker, akshare_retry


def get_fundamentals(
    ticker: Annotated[str, "ticker symbol of the company"],
    curr_date: Annotated[str, "current date in YYYY-MM-DD format"] = None,
):
    try:
        raw_symbol = normalize_a_share_ticker(ticker)

        info_df = akshare_retry(
            lambda: ak.stock_individual_info_em(symbol=raw_symbol)
        )

        if info_df is None or info_df.empty:
            return f"No fundamentals data found for symbol '{ticker}'"

        fields = []
        for _, row in info_df.iterrows():
            item = row.iloc[0]
            value = row.iloc[1]
            if value is not None:
                fields.append(f"{item}: {value}")

        try:
            fin_df = akshare_retry(
                lambda: ak.stock_financial_analysis_indicator(
                    symbol=raw_symbol, start_year="2020"
                )
            )
            if fin_df is not None and not fin_df.empty:
                if curr_date:
                    fin_df["日期"] = pd.to_datetime(fin_df["日期"])
                    cutoff = pd.Timestamp(curr_date)
                    fin_df = fin_df[fin_df["日期"] <= cutoff]

                if not fin_df.empty:
                    latest = fin_df.iloc[0]
                    metric_cols = [
                        "摊薄每股收益(元)", "每股净资产(元)", "每股资本公积金(元)",
                        "净资产收益率(%)", "净利润率(%)", "总资产周转率(次)",
                        "资产负债比率(%)", "流动比率(%)",
                    ]
                    for col in metric_cols:
                        if col in latest.index and pd.notna(latest[col]):
                            fields.append(f"{col}: {latest[col]}")
        except Exception:
            pass

        header = f"# Company Fundamentals for {ticker.upper()}\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        return header + "\n".join(fields)

    except Exception as e:
        return f"Error retrieving fundamentals for {ticker}: {str(e)}"


def get_balance_sheet(
    ticker: Annotated[str, "ticker symbol of the company"],
    freq: Annotated[str, "frequency of data: 'annual' or 'quarterly'"] = "quarterly",
    curr_date: Annotated[str, "current date in YYYY-MM-DD format"] = None,
):
    try:
        raw_symbol = normalize_a_share_ticker(ticker)

        data = akshare_retry(
            lambda: ak.stock_zcfz_em(symbol=raw_symbol)
        )

        if data is None or data.empty:
            return f"No balance sheet data found for symbol '{ticker}'"

        date_col = None
        for col_name in ["报告期", "日期", "END_DATE"]:
            if col_name in data.columns:
                date_col = col_name
                break

        if date_col and curr_date:
            data[date_col] = pd.to_datetime(data[date_col])
            cutoff = pd.Timestamp(curr_date)
            data = data[data[date_col] <= cutoff]

        # AKShare returns reports sorted by date descending;
        # head(4) selects the most recent 4 quarterly reports,
        # head(1) selects the most recent annual report.
        if freq.lower() == "quarterly":
            if date_col:
                data = data.head(4)
        else:
            if date_col:
                data = data.head(1)

        if data.empty:
            return f"No balance sheet data found for symbol '{ticker}'"

        csv_string = data.to_csv(index=False)

        header = f"# Balance Sheet data for {ticker.upper()} ({freq})\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        return header + csv_string

    except Exception as e:
        return f"Error retrieving balance sheet for {ticker}: {str(e)}"


def get_cashflow(
    ticker: Annotated[str, "ticker symbol of the company"],
    freq: Annotated[str, "frequency of data: 'annual' or 'quarterly'"] = "quarterly",
    curr_date: Annotated[str, "current date in YYYY-MM-DD format"] = None,
):
    try:
        raw_symbol = normalize_a_share_ticker(ticker)

        data = akshare_retry(
            lambda: ak.stock_xjll_em(symbol=raw_symbol)
        )

        if data is None or data.empty:
            return f"No cash flow data found for symbol '{ticker}'"

        date_col = None
        for col_name in ["报告期", "日期", "END_DATE"]:
            if col_name in data.columns:
                date_col = col_name
                break

        if date_col and curr_date:
            data[date_col] = pd.to_datetime(data[date_col])
            cutoff = pd.Timestamp(curr_date)
            data = data[data[date_col] <= cutoff]

        # AKShare returns reports sorted by date descending;
        # head(4) selects the most recent 4 quarterly reports,
        # head(1) selects the most recent annual report.
        if freq.lower() == "quarterly":
            if date_col:
                data = data.head(4)
        else:
            if date_col:
                data = data.head(1)

        if data.empty:
            return f"No cash flow data found for symbol '{ticker}'"

        csv_string = data.to_csv(index=False)

        header = f"# Cash Flow data for {ticker.upper()} ({freq})\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        return header + csv_string

    except Exception as e:
        return f"Error retrieving cash flow for {ticker}: {str(e)}"


def get_income_statement(
    ticker: Annotated[str, "ticker symbol of the company"],
    freq: Annotated[str, "frequency of data: 'annual' or 'quarterly'"] = "quarterly",
    curr_date: Annotated[str, "current date in YYYY-MM-DD format"] = None,
):
    try:
        raw_symbol = normalize_a_share_ticker(ticker)

        data = akshare_retry(
            lambda: ak.stock_lrb_em(symbol=raw_symbol)
        )

        if data is None or data.empty:
            return f"No income statement data found for symbol '{ticker}'"

        date_col = None
        for col_name in ["报告期", "日期", "END_DATE"]:
            if col_name in data.columns:
                date_col = col_name
                break

        if date_col and curr_date:
            data[date_col] = pd.to_datetime(data[date_col])
            cutoff = pd.Timestamp(curr_date)
            data = data[data[date_col] <= cutoff]

        # AKShare returns reports sorted by date descending;
        # head(4) selects the most recent 4 quarterly reports,
        # head(1) selects the most recent annual report.
        if freq.lower() == "quarterly":
            if date_col:
                data = data.head(4)
        else:
            if date_col:
                data = data.head(1)

        if data.empty:
            return f"No income statement data found for symbol '{ticker}'"

        csv_string = data.to_csv(index=False)

        header = f"# Income Statement data for {ticker.upper()} ({freq})\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        return header + csv_string

    except Exception as e:
        return f"Error retrieving income statement for {ticker}: {str(e)}"
