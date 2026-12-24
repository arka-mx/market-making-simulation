import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # draw to files only, no pop-up window
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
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
paths_fixed = []
paths_adaptive = []
prices_fixed = []   # true stock price over time, one path per seed
prices_adaptive = []
for seed in range(100):
    trades_fixed, ticks_fixed = run_simulation(make_crowd(), n_ticks=10000, seed=seed, market_maker=MarketMaker(alpha=0, gamma=0, trade_cost=0.01), step_size=0.10, jump_tick=1500, jump_size=2.0, impact_gamma = 0.005, depth=10,temp_impact = 0.05,temp_decay = 0.9)
    trades_adaptive, ticks_adaptive = run_simulation(make_crowd(), n_ticks=10000, seed=seed, market_maker=MarketMaker(alpha=0.03, gamma=0.01, trade_cost=0.01), step_size=0.10, jump_tick=1500, jump_size=2.0, impact_gamma = 0.005, depth=10,temp_impact = 0.05,temp_decay = 0.9)
    fixed_footprint.append(float(ticks_fixed["pnl"].iloc[-1]))
    adaptive_footprint.append(float(ticks_adaptive["pnl"].iloc[-1]))
    paths_fixed.append(ticks_fixed["pnl"].to_numpy())
    paths_adaptive.append(ticks_adaptive["pnl"].to_numpy())
    prices_fixed.append(ticks_fixed["true_price"].to_numpy())
    prices_adaptive.append(ticks_adaptive["true_price"].to_numpy())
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

fixed_pnl = np.array(fixed_footprint)
adaptive_pnl = np.array(adaptive_footprint)
gap = adaptive_pnl - fixed_pnl  # one number per seed: adaptive minus fixed
n = len(gap)

print("Summary over", n, "seeds")
print("Average final profit, fixed:   ", round(fixed_pnl.mean(), 1))
print("Average final profit, adaptive:", round(adaptive_pnl.mean(), 1))
print("Average gap (adaptive - fixed):", round(gap.mean(), 1))
print("Uncertainty of that average:   ", round(gap.std(ddof=1) / np.sqrt(n), 1))
print("Seeds where adaptive won:      ", int((gap > 0).sum()), "of", n)

# ---- PDF report: summary page, then one page of plots for fixed and one for adaptive ----
def plot_page(pdf, name, final_pnl, paths, color):
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.5))
    for path in paths:
        ax[0].plot(path, color=color, alpha=0.25, lw=0.8)
    ax[0].plot(np.mean(paths, axis=0), color="black", lw=2, label="average over seeds")
    ax[0].axhline(0, color="grey", lw=0.8)
    ax[0].set_title("Profit over time, one line per seed")
    ax[0].set_xlabel("tick")
    ax[0].set_ylabel("profit")
    ax[0].legend()
    ax[1].bar(range(len(final_pnl)), final_pnl, color=color)
    ax[1].axhline(0, color="grey", lw=0.8)
    ax[1].set_title("Final profit per seed")
    ax[1].set_xlabel("seed")
    ax[1].set_ylabel("final profit")
    ax[2].hist(final_pnl, bins=20, color=color)
    ax[2].axvline(np.mean(final_pnl), color="black", lw=2, label="average")
    ax[2].axvline(0, color="grey", lw=0.8)
    ax[2].set_title("Spread of final profit")
    ax[2].set_xlabel("final profit")
    ax[2].set_ylabel("number of seeds")
    ax[2].legend()
    fig.suptitle(name + " market maker, " + str(len(final_pnl)) + " seeds", fontsize=14)
    fig.tight_layout()
    pdf.savefig(fig)
    plt.close(fig)

def price_page(pdf):
    """Stock price over time. With price impact on, each market maker gets its own price paths."""
    fig, ax = plt.subplots(1, 2, figsize=(15, 4.5), sharey=True)
    for a, name, prices, color in ((ax[0], "Fixed", prices_fixed, "#c44e52"),
                                   (ax[1], "Adaptive", prices_adaptive, "#4477aa")):
        for path in prices:
            a.plot(path, color=color, alpha=0.25, lw=0.8)
        a.plot(np.mean(prices, axis=0), color="black", lw=2, label="average over seeds")
        a.axhline(100, color="grey", lw=0.8, ls="--", label="start price")
        a.set_title(name + " market maker: stock price, one line per seed")
        a.set_xlabel("tick")
        a.legend()
    ax[0].set_ylabel("true price")
    fig.tight_layout()
    pdf.savefig(fig)
    plt.close(fig)

summary = [
    "Multi-seed experiment: fixed vs adaptive market maker",
    "",
    "Seeds: " + str(n),
    "Average final profit, fixed:    " + str(round(fixed_pnl.mean(), 1)),
    "Average final profit, adaptive: " + str(round(adaptive_pnl.mean(), 1)),
    "Average gap (adaptive - fixed): " + str(round(gap.mean(), 1)),
    "Uncertainty of that average:    " + str(round(gap.std(ddof=1) / np.sqrt(n), 1)),
    "Seeds where adaptive won:       " + str(int((gap > 0).sum())) + " of " + str(n),
]
out_pdf = Path(__file__).parent / "seeds_results.pdf"
with PdfPages(out_pdf) as pdf:
    fig = plt.figure(figsize=(8.5, 4))
    fig.text(0.05, 0.9, "\n".join(summary), va="top", family="monospace", fontsize=11)
    pdf.savefig(fig)
    plt.close(fig)
    plot_page(pdf, "Fixed", fixed_pnl, paths_fixed, "#c44e52")
    plot_page(pdf, "Adaptive", adaptive_pnl, paths_adaptive, "#4477aa")
    price_page(pdf)
print("PDF saved to", out_pdf)
