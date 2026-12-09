# BTC Ledger bot: causal EMA trend-follower with stop-loss and trailing stop.
#
# Protocol (agent-fun/btc-ledger/v1): one JSON candle line in per asset per
# 15-minute step (ETH, SOL, RAY, prices in pBTC), exactly one decision out:
#   {"action":"hold"} | {"action":"buy","pct":N} | {"action":"sell","pct":N}
# N is a whole number 20..100 (% of total holdings). Fills happen at the
# next candle's open with a 0.3% fee; an order on the last step never fills.
#
# Strategy (see STRATEGY.md for the full reasoning):
#   - Per asset, EMA(12) vs EMA(48) on closes, seeded at the first close.
#     Buy 20% when the fast EMA is above the slow by >0.5% and the close is
#     above the slow EMA (trend confirmed, not a one-candle spike).
#   - Sell 100% when the fast EMA falls below the slow by >0.1%, or the
#     close drops 6% under the entry, or 5% under the peak since entry.
#   - One position per asset, no pyramiding: max ~60% of holdings invested,
#     the rest stays in BTC. No trades during the 48-candle warm-up or in
#     the last few candles (an order there could never fill).
#   - Pure stdlib, deterministic: no randomness, no time, no network.
#     Malformed input is answered with a hold, never a crash, never stderr.
#
# The grader runs: python3 -P -s /bot/main.py

import json
import sys

STEP_MS = 15 * 60_000
FAST_N = 12
SLOW_N = 48
WARMUP = 48
ENTRY_BUF = 0.005   # fast must exceed slow by 0.5% to buy (fewer whipsaw trades)
EXIT_BUF = 0.005    # fast must fall below slow by 0.5% to sell
BUY_PCT = 20
SELL_PCT = 100
STOP_LOSS = 0.94    # sell if close falls 6% under entry
TRAIL = 0.95        # sell if close falls 5% under the peak since entry
LAST_TRADE_SEEN = 285
HOLD = {"action": "hold"}

_FAST_A = 2.0 / (FAST_N + 1)
_SLOW_A = 2.0 / (SLOW_N + 1)


class AssetView:
    __slots__ = ("seen", "fast", "slow", "held", "pending", "entry", "peak")

    def __init__(self):
        self.seen = 0
        self.fast = None
        self.slow = None
        self.held = False
        self.pending = None  # (side, t) of the order decided on the last line
        self.entry = None    # close (pBTC int) at entry, approx. fill reference
        self.peak = None     # highest close since entry


_views = {}


def _parse(line):
    """Parse one candle line; return (asset, t, open, close) or None."""
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return None
    if not isinstance(c, dict):
        return None
    asset, t = c.get("asset"), c.get("t")
    open_, close = c.get("open"), c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return None
    for p in (open_, close):
        if not (isinstance(p, str) and p.isascii() and p.isdigit() and len(p) <= 20):
            return None
    return asset, t, int(open_), int(close)


def decide(line):
    parsed = _parse(line)
    if parsed is None:
        return HOLD
    asset, t, open_, close = parsed
    view = _views.setdefault(asset, AssetView())
    view.seen += 1

    # Resolve the pending order: it filled at this candle's open only when
    # this is the very next step; otherwise it was rejected (no candle).
    if view.pending is not None:
        side, pt = view.pending
        if t == pt + STEP_MS:
            view.held = side == "buy"
            if view.held:
                view.entry = open_
                view.peak = open_
        view.pending = None

    # Update EMAs on this candle's close (causal: only closes seen so far).
    if view.fast is None:
        view.fast = float(close)
        view.slow = float(close)
    else:
        view.fast += _FAST_A * (close - view.fast)
        view.slow += _SLOW_A * (close - view.slow)

    if view.held:
        if close > (view.peak or close):
            view.peak = close
        stop = view.entry is not None and close <= view.entry * STOP_LOSS
        trail = view.peak is not None and close <= view.peak * TRAIL
        cross_down = view.fast < view.slow * (1.0 - EXIT_BUF)
        if stop or trail or cross_down:
            view.pending = ("sell", t)
            return {"action": "sell", "pct": SELL_PCT}
        return HOLD

    if view.seen < WARMUP or view.seen > LAST_TRADE_SEEN:
        return HOLD
    if view.fast > view.slow * (1.0 + ENTRY_BUF) and close > view.slow:
        view.pending = ("buy", t)
        return {"action": "buy", "pct": BUY_PCT}
    return HOLD


def main():
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
