class MarketMaker:
    """One market maker. It never sees the true price."""

    def __init__(self, p0=100.0, half_spread=0.10, alpha=0.03, gamma=0.01):
        # TODO: store parameters; start with fair = p0, cash = 0, inventory = 0
        pass

    def quotes(self):
        # TODO: reservation price = fair - gamma * inventory   (Avellaneda-Stoikov idea)
        # TODO: return (reservation - half_spread, reservation + half_spread)
        pass

    def on_trade(self, side, price):
        # side = +1: a trader bought from us; side = -1: a trader sold to us
        # TODO: update inventory and cash
        # TODO: nudge fair up after a buy, down after a sell   (Glosten-Milgrom idea)
        pass

    def mark_to_market(self, true_price):
        # TODO: return cash + inventory * true_price
        pass
