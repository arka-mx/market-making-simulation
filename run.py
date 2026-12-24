import sys
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from simulation import run_simulation
from market_maker import MarketMaker
from traders import (
    RandomTrader,
    InformedTrader,
    LateInformedTrader,
    MomentumTrader,
    MeanReversionTrader,
    ToxicFlowTrader,
    StaleQuoteHFT,
    NoiseNewsTrader,
)

def make_crowd():
    """A fresh crowd for each run, because some traders keep state (like a running burst)."""
    return [RandomTrader(),RandomTrader(),InformedTrader(lag=0),LateInformedTrader(delay=3),InformedTrader(lag=0),MomentumTrader(),MeanReversionTrader(),ToxicFlowTrader(),StaleQuoteHFT(min_edge=0.2),NoiseNewsTrader()]

crowd = make_crowd()
trades_fixed, ticks_fixed = run_simulation(make_crowd(), n_ticks=3000, seed=0, market_maker=MarketMaker(alpha=0, gamma=0.0, trade_cost=0.01), step_size=0.10, jump_tick=1500, jump_size=2.0, impact_gamma = 0.005, depth=10,temp_impact = 0.05,temp_decay = 0.9)
trades_adaptive, ticks_adaptive = run_simulation(make_crowd(), n_ticks=3000, seed=0, market_maker=MarketMaker(alpha=0.03, gamma=0.01, trade_cost=0.01), step_size=0.10, jump_tick=1500, jump_size=2.0, impact_gamma = 0.005, depth=10,temp_impact = 0.05,temp_decay = 0.9)

print("Average market maker edge and markout per trade, by trader type (negative = market maker lost)")
print("edge = vs the true price at the trade, markout = vs the true price 5 ticks later")
edge = pd.DataFrame({
    "fixed edge": trades_fixed.groupby("trader").mm_edge.mean(),
    "fixed markout": trades_fixed.groupby("trader").markout.mean(),
    "adaptive edge": trades_adaptive.groupby("trader").mm_edge.mean(),
    "adaptive markout": trades_adaptive.groupby("trader").markout.mean(),
})
print(edge.round(3))

print()
print("Final result")
summary = pd.DataFrame({
    "fixed": {
        "trades": len(trades_fixed),
        "final_pnl": ticks_fixed.pnl.iloc[-1],
        "final_inventory": ticks_fixed.inventory.iloc[-1],
        "max_abs_inventory": ticks_fixed.inventory.abs().max(),
    },
    "adaptive": {
        "trades": len(trades_adaptive),
        "final_pnl": ticks_adaptive.pnl.iloc[-1],
        "final_inventory": ticks_adaptive.inventory.iloc[-1],
        "max_abs_inventory": ticks_adaptive.inventory.abs().max(),
    },
})
print(summary.round(1))

print()
print("Market maker profit from each individual trader (sum of edge over all their trades)")
names = {j: f"{j}: {t.kind}" for j, t in enumerate(crowd)}
per_trader = pd.DataFrame({
    "fixed": trades_fixed.groupby("trader_id").mm_edge.sum(),
    "adaptive": trades_adaptive.groupby("trader_id").mm_edge.sum(),
}).reindex(range(len(crowd)))
per_trader.index = [names[j] for j in per_trader.index]
print(per_trader.round(1))
print(per_trader.sum().round(1).to_string())

print()
print("Prices at the end of the run")
start_price = 100.0
# each run has its own price path, because each maker's trades push the price differently
final_true_fixed = ticks_fixed.true_price.iloc[-1]
final_true_adaptive = ticks_adaptive.true_price.iloc[-1]
prices = pd.DataFrame({
    "fixed": {
        "start true price": start_price,
        "final true price": final_true_fixed,
        "true price change": final_true_fixed - start_price,
        "final market maker fair price": ticks_fixed.fair.iloc[-1],
        "fair price error (fair - true)": ticks_fixed.fair.iloc[-1] - final_true_fixed,
    },
    "adaptive": {
        "start true price": start_price,
        "final true price": final_true_adaptive,
        "true price change": final_true_adaptive - start_price,
        "final market maker fair price": ticks_adaptive.fair.iloc[-1],
        "fair price error (fair - true)": ticks_adaptive.fair.iloc[-1] - final_true_adaptive,
    },
})
print(prices.round(2))

