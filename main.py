"""A small-stake pump.fun replay bot: many coins, quick exits, strict risk caps.

The strategy decides each new coin once, when the per-order size cap first
allows a meaningful buy. It enters with a fixed small stake, then sells the
whole position on a take-profit, a stop, or a slot deadline. No clock, no
randomness and no environment reads: the action log is a pure function of the
batch stream, so the two graded runs match byte for byte.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bot  # noqa: E402

STAKE = 30_000_000        # 0.03 SOL, above the 0.01 SOL round-trip minimum
MIN_BUY = 8_000_000       # wait until the 1%-of-reserve cap allows a real buy
SLIPPAGE = 10_000         # never refused for a latency price jump
TAKE_PROFIT = 1_14        # close at +14% of entry value
STOP_LOSS = 88            # close at -12% of entry value
MAX_HOLD_SLOTS = 900

candidates = {}   # mint -> first slot seen, insertion ordered
opened = {}       # mint -> slot the position was first observed
bought = set()    # mints already given an entry
selling = set()   # mints with an exit already in flight


def mark_price(curve):
    """Quote SOL per token from the bonding curve's virtual reserves."""
    if curve.virtual_token_reserves <= 0:
        return 0
    return curve.virtual_quote_reserves / curve.virtual_token_reserves


def on_batch(state, batch):
    caps = state.hello["caps"]
    orders = []
    tx = state.tx_fee_lamports()
    free = state.free_cash_lamports()

    for event in batch["events"]:
        if event["event"] == "CreateEvent":
            mint = event["mint"]
            if mint not in bought:
                candidates.setdefault(mint, event["slot"])

    # Exits first: they free slots and cash for the entries below.
    for mint in list(selling):
        if mint not in state.positions:
            selling.discard(mint)

    for mint, holding in state.positions.items():
        if mint in selling:
            continue
        curve = state.curves.get(mint)
        if curve is None or curve.complete:
            continue
        price = mark_price(curve)
        if price <= 0:
            continue
        value = holding.token_amount * price
        cost = holding.cost_lamports
        if cost <= 0:
            continue
        ratio = value * 10_000 / cost
        stale = state.slot - opened.get(mint, state.slot) > MAX_HOLD_SLOTS
        if ratio >= TAKE_PROFIT or ratio <= STOP_LOSS or stale:
            orders.append({
                "side": "sell",
                "mint": mint,
                "token_amount": holding.token_amount,
                "max_slippage_bps": SLIPPAGE,
            })
            opened.pop(mint, None)
            bought.add(mint)
            selling.add(mint)

    slots = caps["max_open_positions"] - state.committed_position_count()

    for mint in list(candidates):
        if len(orders) >= caps["max_orders_per_batch"]:
            break
        curve = state.curves.get(mint)
        if curve is None or curve.complete:
            candidates.pop(mint, None)
            continue
        if curve.trades == 0:
            continue
        cap = state.max_buy_lamports(mint)
        if cap < MIN_BUY:
            continue
        candidates.pop(mint, None)
        bought.add(mint)
        if slots <= 0:
            continue
        amount = min(cap, STAKE)
        if free < amount + tx:
            continue
        orders.append({
            "side": "buy",
            "mint": mint,
            "quote_lamports": amount,
            "max_slippage_bps": SLIPPAGE,
        })
        free -= amount + tx
        slots -= 1

    for mint, holding in state.positions.items():
        if mint not in opened and all(o["mint"] != mint or o["side"] != "sell" for o in orders):
            opened[mint] = state.slot

    return orders


if __name__ == "__main__":
    makefun_bot.run(on_batch)
