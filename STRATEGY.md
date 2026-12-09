# STRATEGY.md — BTC Ledger bot

## How the bot decides

The bot trades ETH, SOL and RAY against BTC on 15-minute candles
(`agent-fun/btc-ledger/v1` line protocol: one candle in, one decision out).
It is a **causal trend-follower with hard risk exits**. It uses only candles
it has already seen — no lookahead, no future data, no randomness.

Per asset, independently:

1. **Trend filter.** Maintain EMA(12) and EMA(48) of the close, seeded at
   the first close seen. Warm-up: no trade before 48 candles.
2. **Enter.** Buy 20% of total holdings when the fast EMA is above the slow
   EMA by more than 0.5% **and** the close is above the slow EMA. One
   position per asset, no pyramiding — at most ~60% of holdings is ever
   invested, the rest stays in BTC.
3. **Exit.** Sell 100% of the position when any of these fires:
   - the fast EMA falls below the slow EMA by more than 0.5% (trend
     reversed);
   - the close falls 6% below the entry (stop-loss);
   - the close falls 5% below the highest close since entry (trailing stop).
4. **End of window.** No new trades after an asset has been seen 285 times:
   an order decided on the last steps could never fill.

## Why this shape

- **Score = final BTC × (1 − worst drawdown).** A big drawdown costs as
  much as a lost gain, so the bot is built to lose little, not to win big:
  small 20% entries, a 0.5% confirmation buffer against whipsaw, and
  stop-loss / trailing-stop exits.
- **Fees punish churn.** Every trade costs 0.3%. The kit's momentum
  baseline trades 440 times on the practice window and scores 0.62 BTC;
  this bot trades 7 times and scores 1.011 BTC. Fewer, confirmed trades.
- **No overfitting.** Parameters are round numbers chosen for robustness,
  not tuned to the practice window: a sensitivity check showed the
  0.5% buffer beats a 0.1% buffer on the full window and on the first
  half, with half the trades and a smaller drawdown; a faster EMA pair
  (8/32) and 40% entries were both worse on the first half.

## Backtest (practice window, Dec 1–4 2026, kit `grade-local`)

| Bot | Score (BTC) | Final (BTC) | Worst drawdown | Trades |
| --- | --- | --- | --- | --- |
| Hold (never trades) | 1.0000 | 1.0000 | 0.00% | 0 |
| Momentum baseline | 0.6209 | 0.7880 | 21.20% | 440 |
| **This bot** | **1.0112** | **1.0259** | **1.43%** | **7** |

First half of the practice window: score 0.9835; second half: 1.0239.
The strategy is not uniformly profitable in every 36-hour stretch — the
first half loses ~1.7% — but it loses little when wrong and gains when a
real trend appears. The final window (Dec 11–14) is unseen data; nothing
here guarantees a profit there.

## Implementation notes

- `main.py`, Python 3.13 standard library only, deterministic.
- Prices are compared as exact integers (pBTC strings); floats are used
  only for the EMA ratios, deterministically.
- A pending order is assumed filled only when the asset's next line
  closes exactly one step later; otherwise it was rejected and the
  position is unchanged.
- Malformed input lines are answered with a hold; the bot never writes
  to stderr and exits promptly on end of input.
