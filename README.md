<div align="center">

# trading-signals-mcp

**Trading signals for Indian stocks, inside a chat with Claude.**

![Node.js 18+](https://img.shields.io/badge/Node.js-18+-339933?logo=nodedotjs&logoColor=white)
![Claude MCP_server](https://img.shields.io/badge/Claude-MCP_server-D97757?logo=anthropic&logoColor=white)
![18 tests passing](https://img.shields.io/badge/tests-18_passing-1f883d?logo=nodedotjs&logoColor=white)
![MIT licence](https://img.shields.io/badge/licence-MIT-555555)

[Tools](#tools-11) · [Setup](#setup-claude-code) · [Tests](#tests) · [Limits](#limits)

![Claude Code asks Kite MCP for price history, passes the arrays to trading-signals MCP, gets signals back, and alerts go to Telegram.](docs/architecture.svg)

</div>

An MCP server that gives Claude a set of trading tools for Indian equities: a 6-strategy scanner, pairs z-scores, a market-regime check, risk-based position sizing and Telegram alerts.

It runs **next to [Zerodha's official Kite MCP](https://github.com/zerodha/kite-mcp-server)**. Kite fetches the prices; this server does the maths. Claude moves the data between them, so one request like *"scan my watchlist and alert me on anything actionable"* uses both.

| | |
|---|---|
| **Tools** | 11 |
| **Can it place a trade?** | No. It only does maths on the prices it is given |
| **Can it see my broker account?** | No. Zerodha's own server handles the login and prices |
| **Is it a proven strategy?** | No. These are rules, not a tested trading system. Not financial advice |

## Why two servers

- **Kite MCP owns the broker connection**: login (Zerodha 2FA), live prices, history, holdings. I didn't want my code anywhere near credentials or order placement.
- **This server is pure computation.** Every signal is a plain function of the price arrays it is given. That makes it easy to test (18 tests, no network) and impossible for it to place a trade.
- **Claude is the glue.** It decides which tickers to fetch, passes the arrays across, and explains the results.

## Tools (11)

| Tool | What it does | Needs |
|---|---|---|
| `scan_stock` | Runs all 6 strategies on one stock and scores it | OHLCV, 201+ days for full coverage |
| `multi_scan` | Same, for many stocks; ranks them by priority score | OHLCV per stock |
| `compute_momentum` | 50/200-day moving-average crossover | 201+ closes |
| `batch_momentum` | Momentum for many tickers, flags BUY/SELL | closes per ticker |
| `compute_pair` | Pairs trade: z-score of the log price spread | 70+ closes per leg |
| `batch_pairs` | Pairs for many pairs, flags entries | closes per leg |
| `detect_regime` | Trending up / down, sideways or high volatility, with the strategy that suits it | 21+ closes |
| `position_size` | Shares to buy for a given risk %, stop-loss % and capital | capital, price |
| `send_alert` | Sends a Markdown message to Telegram | `.env` |
| `alert_momentum` | Formats and sends a momentum alert | signal fields |
| `get_watchlist` | The tracked tickers and pairs | none |

### The 6 strategies in `scan_stock` / `multi_scan`

| Strategy | Signal |
|---|---|
| Momentum (50/200 SMA) | BUY / SELL on a crossover, else BULLISH / BEARISH |
| 18 EMA breakout | BUY / SELL when the close crosses the 18-day EMA |
| Elder impulse (13 EMA + MACD histogram) | BUY when both rise, SELL when both fall |
| 80/20 candle | Reversal after a candle whose body is 80%+ of its range |
| Volume spike | Breakout or sell-off on 2.5x average volume |
| ADX (14) | Trend strength: TRENDING above 25, RANGING below 20 |

Each actionable signal adds 10 to a stock's priority score, ADX confirmation adds 5 and a volume spike adds 3.

## Setup (Claude Code)

```bash
git clone https://github.com/shre6701/trading-signals-mcp
cd trading-signals-mcp
npm install
npm test                      # 18 tests, about a second
cp .mcp.json.example .mcp.json
cp .env.example .env          # optional: Telegram bot token + chat id
claude                        # then /mcp: both servers should be listed
```

`.mcp.json` registers both servers. The first time Claude calls a Kite tool, Zerodha asks you to log in in the browser. Without Telegram set up, alerts are printed to the console instead. To scan offline, save Kite candles to `scan_input.json` and run `node run_scan.mjs`.

## Tests

`npm test` runs 18 tests with Node's built-in runner:

- **Signal maths** on fixed price series: crossovers fire on the right bar, z-scores and regimes classify known shapes correctly, scans rank stocks with signals first.
- **Position sizing**, including the edge case below.
- **End to end:** starts the real server over stdio, checks it lists exactly 11 tools, and calls `position_size` through MCP.

## Changes from the original version

This started as `trading-mcp-server/` inside [quant_models](https://github.com/shre6701/quant_models). Moving it here I:

- added the test suite;
- moved position sizing into `src/sizing.js` and **fixed a bug**: with a tight stop, the old formula could size a position bigger than the capital (2% risk on 1L with a 0.5% stop asked for 4L of stock). Positions are now capped at the capital, and the result says when the cap applied;
- **fixed the ADX value**: it was a running sum over 14 days instead of the average, so it could go far above 100 and almost every stock read as "TRENDING".

## Limits

- These are rule-based signals, not a tested trading system. The walk-forward backtests and Monte Carlo checks live in the Python engine in [quant_models](https://github.com/shre6701/quant_models).
- The round-trip cost (0.54%) is a fixed estimate.
- Not financial advice. The server never places orders.

## Licence

MIT
