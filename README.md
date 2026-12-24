# Market-Making Simulation

**Question:** who does a market maker lose money to, and how should it adapt?

One market maker quotes a bid and ask. Several traders with different behaviours
trade against those quotes. We measure the market maker's profit per trader type,
which shows adverse selection directly.

## Model
- **Market** (`src/market.py`): hidden true price, random walk plus rare jumps.
- **Market maker** (`src/market_maker.py`): never sees the true price. Learns fair value
  from order flow (Glosten-Milgrom idea) and skews quotes by inventory (Avellaneda-Stoikov idea).
- **Traders** (`src/traders.py`): random, informed (fast and lagged), momentum so far.
- **Loop** (`src/simulation.py`): each tick the true price moves, the MM posts quotes,
  traders act in random order, the MM requotes after every trade, everything is logged.
- **Edge**: for each trade, `mm_edge = side * (price - true_price)`. Negative means the
  market maker lost to that trader.

## Run
```
pip install -r requirements.txt
python run.py          # prints edge per trader type
jupyter notebook       # open notebooks/explore.ipynb
```

## Build order
1. Random + informed + momentum (done, in `run.py`).
2. Add MeanReversion, StaleQuoteHFT, ToxicFlow and NoiseNews traders (done, in `traders.py`).
3. Make the spread adapt to recent losses (toxicity) instead of a fixed `half_spread`.
4. Sweep parameters (`alpha`, `gamma`, `half_spread`, share of informed traders) and plot PnL.
5. Later: several competing market makers.

## Reading list
Glosten-Milgrom (1985), Avellaneda-Stoikov (2008), Cont-Kukanov-Stoikov (2011).
