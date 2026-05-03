## Why

TradingAgents 当前仅支持 yfinance 和 Alpha Vantage 两个数据源，两者均聚焦于海外（美股为主）市场。为了使框架能服务于中国 A 股市场的量化交易场景，需要引入一个能原生访问 A 股数据的免费数据源。AKShare 是一个成熟的、开源的 Python 金融数据接口库，无需 API Key 即可获取中国 A 股的行情、财务报表、新闻等数据，是最佳选择。

## What Changes

- 新增 `tradingagents/dataflows/akshare_data.py` — 实现 `get_stock_data`（A 股 OHLCV 历史行情）
- 新增 `tradingagents/dataflows/akshare_indicator.py` — 实现 `get_indicators`（技术指标计算，复用 stockstats 管线）
- 新增 `tradingagents/dataflows/akshare_fundamentals.py` — 实现 `get_fundamentals`、`get_balance_sheet`、`get_cashflow`、`get_income_statement`（A 股基本面与财务报表）
- 新增 `tradingagents/dataflows/akshare_news.py` — 实现 `get_news`、`get_global_news`、`get_insider_transactions`（A 股新闻与高管增减持数据）
- 新增 `tradingagents/dataflows/akshare_common.py` — AKShare 公共工具函数（ticker 格式转换、错误处理、缓存复用 `load_ohlcv` 的缓存模式）
- 修改 `tradingagents/dataflows/interface.py` — 将 `akshare` 注册为第三个 vendor，添加到 `VENDOR_LIST` 和 `VENDOR_METHODS`
- 修改 `tradingagents/default_config.py` — 在 `data_vendors` 的注释中增加 `akshare` 选项
- 新增 `tests/test_akshare_data_source.py` — 对 AKShare 数据源所有接口的集成测试

**AKShare 各接口与项目适配层方法对照表：**

| 项目方法 | AKShare 接口 | 说明 |
|---|---|---|
| `get_stock_data(symbol, start_date, end_date)` | `stock_zh_a_hist` | A 股日 K 线（前复权），字段映射为 OHLCV |
| `get_indicators(symbol, indicator, curr_date, look_back_days)` | 复用 stockstats 管线 | OHLCV 数据通过 akshare 获取后交给 stockstats 计算指标 |
| `get_fundamentals(ticker, curr_date)` | `stock_individual_info_em` + `stock_financial_analysis_indicator` | 个股基本信息 + 财务指标 |
| `get_balance_sheet(ticker, freq, curr_date)` | `stock_zcfz_em`（东方财富-资产负债表） | 按日期过滤防止前视偏差 |
| `get_cashflow(ticker, freq, curr_date)` | `stock_xjll_em`（东方财富-现金流量表） | 按日期过滤 |
| `get_income_statement(ticker, freq, curr_date)` | `stock_lrb_em`（东方财富-利润表） | 按日期过滤 |
| `get_news(ticker, start_date, end_date)` | `stock_news_em` | 个股新闻（东财） |
| `get_global_news(curr_date, look_back_days, limit)` | `stock_info_global_em` / `news_cctv_date` | 全球财经快讯 |
| `get_insider_transactions(ticker)` | `stock_ggcg_em`（高管持股） | 高管增减持数据 |

**不适配的部分（置空处理）：**
- 无需置空——以上 9 个方法 AKShare 均可提供对应的 A 股数据

## Capabilities

### New Capabilities

- `akshare-data-source`: AKShare 数据源适配层实现，包含 A 股 OHLCV 行情、技术指标、基本面数据（财务报表）、新闻数据、高管增减持等 9 个接口方法，以及 AKShare 专用的 ticker 格式转换、错误处理和缓存机制

### Modified Capabilities

（无已有 spec 的 requirement 变更，以下为代码层面的改动说明）

- `dataflows-interface`: 将 `akshare` 注册为第三个 vendor，添加到 `VENDOR_LIST` 和 `VENDOR_METHODS` 映射表中（纯增量改动，不修改已有的 yfinance/alpha_vantage 条目）
- `default-config`: 在 `data_vendors` 配置注释中增加 `akshare` 选项（纯注释变更）

## Impact

- **新增依赖**: `akshare>=1.18.60` 已在 `pyproject.toml` 中声明，无需额外改动
- **代码范围**: `tradingagents/dataflows/` 目录下新增 5 个文件（`akshare_*.py`），修改 2 个文件（`interface.py`、`default_config.py`）
- **兼容性**: 不修改任何已有数据源（yfinance、alpha_vantage）的代码，仅在 `interface.py` 的 `VENDOR_METHODS` 字典中新增 `akshare` 键值对。已有的 vendor 路由逻辑 (`route_to_vendor`) 无需改动，天然支持新增 vendor
- **配置**: 用户可通过 `data_vendors` 或 `tool_vendors` 配置项将指定类别或工具切换到 `akshare`
- **Ticker 格式**: A 股使用纯数字代码（如 `000001`、`600519`），需在 AKShare 模块内部做 ticker 格式转换（如从 `000001.SZ` 提取 `000001`），不影响上层 agent 使用的原始 ticker
- **测试**: 新增 `tests/test_akshare_data_source.py`，标记为 `@pytest.mark.integration`（因为需要网络访问 akshare 数据源）
