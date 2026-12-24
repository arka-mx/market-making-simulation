from market import Market
from market_maker import MarketMaker
from traders import View
import numpy as np
import pandas as pd

def run_simulation(traders, n_ticks=5000, seed=0, market_maker=None, jump_tick=None, jump_size=0.0, markout_ticks=5,impact_gamma = 0.0, depth=0.0,temp_impact = 0.0,temp_decay = 0.9, step_size=0.10):
    market = Market(seed=seed, step_size=step_size, jump_tick=jump_tick, jump_size=jump_size, impact_gamma = impact_gamma,temp_impact=temp_impact,temp_decay=temp_decay)
    if market_maker is None:
        market_maker = MarketMaker()
    market_maker.sigma = market.step_size  # the maker is told the market's volatility
    rng = np.random.default_rng(seed)
    fill_rng = np.random.default_rng(seed + 1000)  # separate dice for "is this spread too wide?"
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
            # traders who do not know the true price trade less often when the spread is wide (depth = 0 turns this off)
            if depth > 0 and trader.kind in ("random", "noise_news", "momentum", "mean_reversion"):
                extra = max(0.0, (ask - bid) / 2 - 0.10)  # half spread beyond the usual 0.10
                if fill_rng.random() > np.exp(-depth * extra):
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
                "true_price": market.value(0),
                "mm_edge": side * (price - market.value(0)),
            })
            market.permanent_impact(side=side)
            bid,ask = market_maker.quotes()

        ticks.append({
            "tick": i,
            "true_price": true_price,
            "fair": market_maker.fair,
            "inventory": market_maker.inventory,
            "pnl": market_maker.mark_to_market(true_price),
        })

    trades = pd.DataFrame(trades)
    ticks = pd.DataFrame(ticks)

    # markout: the same edge, but against the true price markout_ticks later
    # (negative = the market maker lost once the news showed up)
    if len(trades) > 0:
        later = (trades["tick"] + markout_ticks).clip(upper=len(ticks) - 1)
        later_price = ticks["true_price"].to_numpy()[later.to_numpy()]
        trades["markout"] = trades["side"] * (trades["price"] - later_price)

    return trades, ticks
