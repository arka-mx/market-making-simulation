from market import Market
from market_maker import MarketMaker
from traders import View
import numpy as np
import pandas as pd

def run_simulation(traders, n_ticks=5000, seed=0, market_maker=None):
    market = Market(seed = seed)
    if market_maker is None:
        market_maker = MarketMaker()
    rng = np.random.default_rng(seed)
    ticks = []
    trades = []
    mids = []
    for i in range(n_ticks):
        true_price = market.step()
        bid,ask = market_maker.quotes()
        mids.append((bid + ask) / 2)

        for j in rng.permutation(len(traders)):
            trader = traders[j]
            view = View(i, bid, ask, mids, market)
            action = trader.decide(view, rng)
            if action == 0:
                continue
            side = action
            price = ask if side == 1 else bid
            market_maker.on_trade(side, price)
            trades.append({
                "tick": i,
                "trader": trader.kind,
                "trader_id": int(j),
                "side": side,
                "price": price,
                "true_price": true_price,
                "mm_edge": side * (price - true_price),
            })
            bid,ask = market_maker.quotes()

        ticks.append({
            "tick": i,
            "true_price": true_price,
            "fair": market_maker.fair,
            "inventory": market_maker.inventory,
            "pnl": market_maker.mark_to_market(true_price),
        })

    return pd.DataFrame(trades), pd.DataFrame(ticks)
