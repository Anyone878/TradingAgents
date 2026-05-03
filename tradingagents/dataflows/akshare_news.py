from typing import Annotated
from datetime import datetime
from dateutil.relativedelta import relativedelta
import pandas as pd
import akshare as ak

from .akshare_common import normalize_a_share_ticker, akshare_retry


def get_news(
    ticker: str,
    start_date: str,
    end_date: str,
) -> str:
    try:
        raw_symbol = normalize_a_share_ticker(ticker)

        data = akshare_retry(
            lambda: ak.stock_news_em(symbol=raw_symbol)
        )

        if data is None or data.empty:
            return f"No news found for {ticker} between {start_date} and {end_date}"

        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")

        news_str = ""
        filtered_count = 0

        for _, row in data.iterrows():
            pub_date = None
            for col_name in ["发布时间", "datetime", "时间"]:
                if col_name in row.index and pd.notna(row[col_name]):
                    try:
                        pub_date = pd.to_datetime(row[col_name])
                    except Exception:
                        pass
                    break

            if pub_date is not None:
                pub_naive = pub_date.replace(tzinfo=None) if hasattr(pub_date, "tzinfo") else pub_date
                if not (start_dt <= pub_naive <= end_dt + relativedelta(days=1)):
                    continue

            title_col = None
            for col_name in ["新闻标题", "title", "标题"]:
                if col_name in data.columns:
                    title_col = col_name
                    break
            title = row[title_col] if title_col else "No title"

            source_col = None
            for col_name in ["新闻来源", "source", "来源"]:
                if col_name in data.columns:
                    source_col = col_name
                    break
            source = row[source_col] if source_col else "Unknown"

            content_col = None
            for col_name in ["新闻内容", "content", "内容", "摘要"]:
                if col_name in data.columns:
                    content_col = col_name
                    break
            content = row[content_col] if content_col else ""

            news_str += f"### {title} (source: {source})\n"
            if content:
                news_str += f"{content}\n"
            news_str += "\n"
            filtered_count += 1

        if filtered_count == 0:
            return f"No news found for {ticker} between {start_date} and {end_date}"

        return f"## {ticker} News, from {start_date} to {end_date}:\n\n{news_str}"

    except Exception as e:
        return f"Error fetching news for {ticker}: {str(e)}"


def get_global_news(
    curr_date: str,
    look_back_days: int = 7,
    limit: int = 10,
) -> str:
    try:
        data = akshare_retry(
            lambda: ak.stock_info_global_em()
        )

        if data is None or data.empty:
            return f"No global news found for {curr_date}"

        curr_dt = datetime.strptime(curr_date, "%Y-%m-%d")
        start_dt = curr_dt - relativedelta(days=look_back_days)
        start_date = start_dt.strftime("%Y-%m-%d")

        news_str = ""
        count = 0

        for _, row in data.head(limit).iterrows():
            title_col = None
            for col_name in ["标题", "title", "新闻标题"]:
                if col_name in data.columns:
                    title_col = col_name
                    break
            title = row[title_col] if title_col else "No title"

            content_col = None
            for col_name in ["内容", "content", "摘要", "新闻内容"]:
                if col_name in data.columns:
                    content_col = col_name
                    break
            content = row[content_col] if content_col else ""

            source_col = None
            for col_name in ["来源", "source", "新闻来源"]:
                if col_name in data.columns:
                    source_col = col_name
                    break
            source = row[source_col] if source_col else "Unknown"

            news_str += f"### {title} (source: {source})\n"
            if content:
                news_str += f"{content}\n"
            news_str += "\n"
            count += 1

        if count == 0:
            return f"No global news found for {curr_date}"

        return f"## Global Market News, from {start_date} to {curr_date}:\n\n{news_str}"

    except Exception as e:
        return f"Error fetching global news: {str(e)}"


def get_insider_transactions(
    ticker: Annotated[str, "ticker symbol of the company"],
):
    try:
        raw_symbol = normalize_a_share_ticker(ticker)

        data = akshare_retry(
            lambda: ak.stock_ggcg_em(symbol="全部")
        )

        if data is None or data.empty:
            return f"No insider transactions data found for symbol '{ticker}'"

        code_col = None
        for col_name in ["代码", "股票代码"]:
            if col_name in data.columns:
                code_col = col_name
                break

        if code_col:
            data = data[data[code_col] == raw_symbol]

        if data.empty:
            return f"No insider transactions data found for symbol '{ticker}'"

        csv_string = data.to_csv(index=False)

        header = f"# Insider Transactions data for {ticker.upper()}\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        return header + csv_string

    except Exception as e:
        return f"Error retrieving insider transactions for {ticker}: {str(e)}"
