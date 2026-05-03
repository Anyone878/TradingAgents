## Context

TradingAgents 的 `dataflows` 模块采用 vendor 路由模式：`interface.py` 维护一个 `VENDOR_METHODS` 字典，将 9 个数据方法名映射到各 vendor 的具体实现函数。上层 agent tools（`agents/utils/*.py`）统一调用 `route_to_vendor(method, ...)` 路由到配置指定的 vendor，支持 fallback 链。

当前已有两个 vendor：
- **yfinance** — 通过 `yfinance` 库获取全球股票数据，技术指标使用 `stockstats` 库在本地从 OHLCV 数据计算
- **alpha_vantage** — 通过 Alpha Vantage REST API 获取数据，需要 API Key

AKShare 的定位是第三个 vendor，专为中国 A 股市场服务，无需 API Key。

**关键约束：**
- 不修改已有 vendor 的任何代码
- 不修改 `route_to_vendor` 路由逻辑
- 新增代码仅在 `VENDOR_METHODS` 中注册新 vendor 的实现函数
- `akshare>=1.18.60` 已在 `pyproject.toml` 中声明

## Goals / Non-Goals

**Goals:**
- 为 `VENDOR_METHODS` 中的全部 9 个方法提供 `akshare` vendor 实现
- 函数签名与现有 vendor 实现完全一致（参数名、参数类型、返回类型）
- 内部处理 A 股 ticker 格式转换，对上层透明
- 复用现有 stockstats 管线计算技术指标
- 复用现有缓存目录结构（`data_cache_dir`）缓存 OHLCV 数据
- 包含对应的集成测试

**Non-Goals:**
- 不修改已有 vendor（yfinance、alpha_vantage）的代码或行为
- 不修改 agent 层（`agents/`）的代码
- 不修改 graph 层（`graph/`）的代码
- 不实现 A 股特有的新数据类型（如龙虎榜、资金流向等），仅适配项目已有的 9 个方法
- 不实现 fallback 链中 akshare 与其他 vendor 之间的自动切换逻辑（已有的 `route_to_vendor` 天然支持）

## Decisions

### 1. 文件组织：5 个新文件，按职责拆分

**选择**: `akshare_common.py`（公共工具）+ `akshare_data.py`（行情）+ `akshare_indicator.py`（指标）+ `akshare_fundamentals.py`（财务）+ `akshare_news.py`（新闻）

**替代方案**: 单一 `akshare.py` 文件（类似 alpha_vantage 的拆分前状态）

**理由**: 与 alpha_vantage 的文件组织模式一致（alpha_vantage 已拆为 `alpha_vantage_stock.py`、`alpha_vantage_indicator.py`、`alpha_vantage_fundamentals.py`、`alpha_vantage_news.py` + `alpha_vantage_common.py`）。按职责拆分使文件保持可维护的大小，且便于定位问题。

### 2. Ticker 格式转换策略：在 akshare_common 内部处理

**选择**: 在 `akshare_common.py` 中提供 `normalize_a_share_ticker(ticker)` 函数，将带交易所后缀的 ticker（如 `000001.SZ`、`600519.SS`）转换为 AKShare 需要的纯数字格式（`000001`、`600519`）。

**理由**: 上层 agent 使用的 ticker 格式可能带有交易所后缀（如 yfinance 风格的 `000001.SZ`），AKShare API 只接受纯数字代码。在底层统一转换，上层无需感知。

**规则**:
- 如果 ticker 已经是纯 6 位数字，直接使用
- 如果包含 `.`，取 `.` 前的部分
- 支持上交所（`SH`/`SS` 后缀）和深交所（`SZ` 后缀）的代码
- 北交所代码也支持（8 开头的 6 位数字）

### 3. OHLCV 数据缓存：复用 `data_cache_dir`，独立缓存文件

**选择**: 使用 `get_config()["data_cache_dir"]` 作为缓存目录，缓存文件命名为 `{symbol}-AKShare-data-{start}-{end}.csv`

**替代方案**: 复用 `stockstats_utils.load_ohlcv` 函数

**理由**: `load_ohlcv` 硬编码了 yfinance 下载逻辑（`yf.download`），不适合直接复用。但缓存目录和命名模式应保持一致。独立的缓存文件名前缀 `AKShare` 避免与 yfinance 缓存冲突。

### 4. 技术指标计算：复用 stockstats 管线

**选择**: 在 `akshare_indicator.py` 中，通过 akshare 获取 OHLCV 数据后，使用 `stockstats.wrap()` 和相同的指标名称进行计算，输出格式与 yfinance 的 `get_stock_stats_indicators_window` 完全一致。

**理由**: 项目中技术指标的值列表（`close_50_sma`, `rsi`, `macd` 等）由 `stockstats` 库定义，alpha_vantage 有独立的 API 端点获取指标，而 yfinance 使用 stockstats 本地计算。AKShare 没有直接的技术指标 API（它只有原始行情数据），所以最佳路径是获取 OHLCV 后交给 stockstats 计算。

### 5. 财务报表数据获取与日期过滤

**选择**: 使用东方财富数据源的 AKShare 接口（`_em` 后缀），返回 DataFrame 后按 `curr_date` 过滤（报表期截止日 ≤ curr_date），防止前视偏差。

**理由**: 与 yfinance 的 `filter_financials_by_date` 逻辑一致。AKShare 的东财接口返回的 DataFrame 中包含 `报告期` 列，可直接用于日期过滤。

### 6. 新闻数据

**选择**:
- `get_news` → `stock_news_em(symbol)` 获取个股新闻
- `get_global_news` → `stock_info_global_em()` 获取全球财经快讯

**理由**: AKShare 的 `stock_news_em` 返回指定个股的新闻列表，包含标题、内容、来源、时间。`stock_info_global_em` 返回全球宏观财经新闻。两者都是免费的东财数据源，无需 API Key。

### 7. 错误处理与 Rate Limiting

**选择**: 在 `akshare_common.py` 中实现重试装饰器，处理网络超时和频率限制。AKShare 没有像 Alpha Vantage 那样的显式 rate limit 错误码，但频繁调用可能触发 IP 限制。

**理由**: 与 yfinance 的 `yf_retry` 和 Alpha Vantage 的 `AlphaVantageRateLimitError` 保持一致的错误处理模式。

### 8. 测试策略

**选择**: 在 `tests/test_akshare_data_source.py` 中，每个接口方法一个测试函数，使用真实的 A 股代码（如 `000001` 平安银行、`600519` 贵州茅台）调用 AKShare API，验证返回数据非空且格式正确。所有测试标记为 `@pytest.mark.integration`。

**理由**: AKShare 是免费的本地库调用（无需 API Key），集成测试成本低。使用真实数据验证格式正确性比 mock 更可靠。

## Risks / Trade-offs

- **[AKShare API 稳定性]** → AKShare 的接口名称和返回字段可能随版本更新变化。缓解：在 `akshare_common.py` 中封装所有 akshare 调用，集中管理接口名称映射；在 pyproject.toml 中锁定最低版本 `>=1.18.60`
- **[网络依赖]** → AKShare 的数据来自东财、新浪等网站的爬虫接口，可能因网站变更而失效。缓解：实现重试机制和错误降级（返回空数据而非抛异常），与现有 vendor 的错误处理模式一致
- **[A 股 ticker 歧义]** → 同一个 6 位代码可能在上交所和深交所存在（实际上不会，因为代码前缀区分了交易所：60x/68x 上交所，00x/30x 深交所，8xx 北交所）。缓解：`normalize_a_share_ticker` 按前缀规则自动判断交易所，必要时也支持带后缀的 ticker
- **[缓存一致性]** → 如果用户在 yfinance 和 akshare 之间切换，同一个 ticker 会有两份缓存文件。缓解：缓存文件名包含 vendor 标识，不会冲突；数据源切换时各自独立刷新缓存
- **[stockstats 指标一致性]** → 不同 OHLCV 数据源（前复权/后复权）可能导致指标值有微小差异。缓解：AKShare 使用前复权（`adjust="qfq"`），与 yfinance 的 `auto_adjust=True` 行为接近
