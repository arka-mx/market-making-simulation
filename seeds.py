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

adaptive_footprint=[]
fixed_footprint = []
all_trades_fixed = []
all_trades_adaptive = []
for seed in range(100):
    trades_fixed, ticks_fixed = run_simulation(make_crowd(), n_ticks=3000, seed=seed, market_maker=MarketMaker(alpha=0, gamma=0), jump_tick=1500, jump_size=2.0)
    trades_adaptive, ticks_adaptive = run_simulation(make_crowd(), n_ticks=3000, seed=seed, market_maker=MarketMaker(alpha=0.03, gamma=0.01), jump_tick=1500, jump_size=2.0)
    fixed_footprint.append(float(ticks_fixed["pnl"].iloc[-1]))
    adaptive_footprint.append(float(ticks_adaptive["pnl"].iloc[-1]))
    all_trades_fixed.append(trades_fixed.assign(seed=seed))
    all_trades_adaptive.append(trades_adaptive.assign(seed=seed))

trades_fixed_all = pd.concat(all_trades_fixed, ignore_index=True)
trades_adaptive_all = pd.concat(all_trades_adaptive, ignore_index=True)

print("Final profit per seed, fixed:")
print(fixed_footprint)
print("Final profit per seed, adaptive:")
print(adaptive_footprint)
print("All trades, fixed:", trades_fixed_all.shape)
print(trades_fixed_all)
print("All trades, adaptive:", trades_adaptive_all.shape)
print(trades_adaptive_all)

