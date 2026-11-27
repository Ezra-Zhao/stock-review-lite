# stock-review-lite · 自选股复盘日报（轻量版）

**Fork 一下、改一个清单文件，每个交易日收盘后自动生成一份自选股复盘日报——纯事实表格，免 API key、免 LLM、免服务器。**

> ⚠️ **不是投资建议 / Not investment advice**
> 本工具只把公开行情数据整理成事实表格：不含评级、不含预测、不含买卖建议。数据来自免费公开源，可能存在延迟或修订，请以交易所与券商数据为准。
> Facts only — no ratings, no forecasts, no buy/sell suggestions.

[English](README.en.md) · [Español](README.es.md) · [Português](README.pt.md)

## 报告长什么样

每个交易日生成一份 `reports/YYYY-MM-DD.md`，例如 2026-11-27（半日市，成交量偏低）实际生成的结果：

| Symbol | Close | Day % | Vol vs 20D Avg | From 52W High | From 52W Low | vs MA20 | vs MA60 |
|---|---:|---:|---:|---:|---:|---:|---:|
| AAPL | 358.46 | +0.81% | 0.27× | -0.66% | +47.26% | +2.67% | +5.19% |
| MSFT | 491.10 | +0.24% | 0.23× | -12.17% | +40.64% | -4.68% | -4.78% |
| SPY | 725.71 | +1.26% | 0.39× | -7.15% | +15.32% | -1.69% | -4.27% |

每行只有可核对的事实：收盘价、当日涨跌、成交量相对前 20 个交易日均量的倍数、距 52 周高/低的位置、相对 MA20/MA60 均线的偏离。

## 5 分钟上手

1. **Fork 本仓库**到你自己的 GitHub 账号。
2. **编辑 `watchlist.txt`**：每行一个美股代码（示例里是 AAPL / MSFT / SPY），删掉不要的、加上你自己的。
3. **启用工作流**：到你 fork 的仓库 **Actions** 页，启用 “Daily watchlist review”（GitHub 对 fork 仓库的定时工作流默认禁用，需要手动点一次启用）。
4. 完成。此后每个工作日 21:30 UTC（美股收盘后）自动运行，报告提交到 `reports/` 目录；也可以在 Actions 页手动触发（workflow_dispatch）。

想先在本地试跑：

```bash
python3 review.py   # 只用 Python 标准库，无需 pip install
cat reports/*.md
```

## 可选：每天一份 Issue 摘要

默认关闭。如需开启：仓库 **Settings → Secrets and variables → Actions → Variables** 新增变量 `CREATE_SUMMARY_ISSUE` = `true`，工作流会把当日报告同时开成一个 Issue。

## 与 LLM 版日报工具的区别

| | 本工具 | LLM 版工具 |
|---|---|---|
| API key | 不需要 | 需要 LLM API key |
| 每日成本 | 0（GitHub Actions 免费额度内） | 按 token 计费 |
| 内容 | 可复算的事实数字 | 含模型生成的评级与解读 |
| 依赖 | Python 标准库，仅此而已 | 模型服务可用性与输出稳定性 |
| 数据 | Yahoo Finance 免费日线 | 视实现而定 |

## 指标口径

- **Day %**：最新收盘价相对前一交易日收盘价的涨跌幅。
- **Vol vs 20D Avg**：最新成交量 ÷ 此前 20 个交易日平均成交量（不含当日）。
- **From 52W High / Low**：以最近 252 个交易日的最高价/最低价为基准，收盘价距其百分比。
- **vs MA20 / MA60**：收盘价相对最近 20 / 60 个交易日收盘均价的偏离（含当日）。
- 清单里的代码若取不到数据，该行显示 `data unavailable`，不会中断整份报告。
- 报告日期取数据中最新交易日；节假日与半日市按数据源实际返回为准。

## 数据来源

Yahoo Finance 公开图表接口（`query1.finance.yahoo.com/v8/finance/chart`）的日线数据，免费、无需 key。日线为收盘后数据，个别数值在数据源侧可能有小幅修订。

## 文件结构

```
review.py                  # 全部逻辑（标准库实现）
watchlist.txt              # 自选清单，一行一个代码
reports/                   # 每日报告（自动生成并提交）
.github/workflows/daily.yml
```

## License

MIT © 2026 Guangyi Zhao
