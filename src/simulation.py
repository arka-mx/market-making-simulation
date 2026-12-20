def run_simulation(traders, n_ticks=5000, seed=0):
    # For each tick:
    #   1. market.step()                      true price moves
    #   2. bid, ask = mm.quotes()             market maker posts quotes
    #   3. traders act in random order        trader.decide(view, rng)
    #   4. on a trade: price = ask if buy else bid; mm.on_trade(side, price)
    #   5. log the trade, with  mm_edge = side * (price - true_price)
    #      (negative = the market maker lost to that trader: adverse selection)
    #   6. requote after every trade
    #   7. log per tick: true price, mm.fair, inventory, mark_to_market PnL
    # TODO: return (trades DataFrame, ticks DataFrame)
    pass
