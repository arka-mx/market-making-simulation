class View:
    """What a trader sees on its turn: tick, bid, ask, public mid-price history, market."""

    def __init__(self, tick, bid, ask, mid_history, market):
        # TODO: store the five fields
        pass


class Trader:
    kind = "base"

    def decide(self, view, rng):
        """Return +1 (buy at ask), -1 (sell at bid) or 0 (do nothing)."""
        raise NotImplementedError


class RandomTrader(Trader):
    kind = "random"

    def decide(self, view, rng):
        # TODO: with probability p, return a random +1 / -1, else 0
        pass


class InformedTrader(Trader):
    kind = "informed"

    def __init__(self, delay=0):
        # TODO: delay = how many ticks late this trader sees the true price
        pass

    def decide(self, view, rng):
        # TODO: v = view.market.value(lag=delay)
        # TODO: buy if v > ask, sell if v < bid, else 0
        pass


class MomentumTrader(Trader):
    kind = "momentum"

    def decide(self, view, rng):
        # TODO: look at view.mid_history only (public info)
        # TODO: buy if mid rose more than threshold over `window` ticks, sell if it fell
        pass


# Later, one at a time:
# class MeanReversionTrader  - bets against the recent move
# class StaleQuoteHFT        - hits a quote the instant it is stale vs. the true price
# class ParentOrderTrader    - splits one big order into many small pieces
