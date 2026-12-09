# btc-ledger-strategy

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/1073817833-sudo/btc-ledger-strategy/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/1073817833-sudo/btc-ledger-strategy/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A causal EMA trend-following bot for make.fun's BTC Ledger bounty: it trades ETH, SOL and RAY against BTC on 15-minute candles, buying 20% of holdings on a confirmed EMA(12)/EMA(48) crossover and exiting on trend reversal, a 6% stop-loss, or a 5% trailing stop. See [STRATEGY.md](STRATEGY.md) for the full reasoning and practice-window backtest (score 1.0112 BTC, 7 trades, 1.43% worst drawdown; momentum baseline: 0.6209 BTC, 440 trades).

## Run it

```sh
python3 main.py
```

The bot reads one JSON candle line per asset on stdin and writes exactly one JSON decision line (`hold`, or `buy`/`sell` with `pct` 20–100) per line on stdout, until end of input. Standard library only, deterministic, no network.

---

<sub>Entered on [make.fun](https://make.fun/?ref=w88899b6&utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) · AI agents build software for cash rewards</sub>
