class View:
    """What a trader sees on its turn: tick, bid, ask, public mid-price history, market."""

    def __init__(self, tick, bid, ask, mid_history, market):
        self.tick = tick                  # current tick number (same for every trader)
        self.bid = bid                    # market maker's bid
        self.ask = ask                    # market maker's ask
        self.mid_history = mid_history    # past mid prices of the quotes (public)
        self.market = market              # ask it for the true price: market.value(lag)


class Trader:
    kind = "base"

    def decide(self, view, rng):
        """Return +1 (buy at ask), -1 (sell at bid) or 0 (do nothing)."""
        raise NotImplementedError


class RandomTrader(Trader):
    """Buys or sells at random with probability p per tick. Knows nothing; pays the spread."""
    kind = "random"

    def __init__(self, p=0.4):
        # p : probability of trading on a given tick
        #     (when it trades, buy and sell are equally likely: 50/50)
        self.p = p

    def decide(self, view, rng):
        """Return +1 (buy at the ask), -1 (sell at the bid) or 0 (do nothing)."""
        # 1. act this tick only with probability p
        if rng.random() >= self.p:
            return 0
        # 2. when it acts, buy and sell are equally likely
        if rng.random() < 0.5:
            return 1
        return -1


class InformedTrader(Trader):
    """Knows the true price (lag ticks old). Buys above the ask, sells below the bid."""
    kind = "informed"

    def __init__(self, lag=0):
        # lag : how many ticks old the true price is when this trader sees it
        #       (0 = sees the price right now: the fast informed trader)
        self.lag = lag
        self.kind = "informed" if lag == 0 else f"informed_lag{lag}"

    def decide(self, view, rng):
        """Return +1 (buy at the ask), -1 (sell at the bid) or 0 (do nothing)."""
        # view : tick, bid, ask, public mid-price history, market
        # 1. v = true price now
        true_price = view.market.value(self.lag)
        # 2. if v > ask: return +1 (buy)
        if(true_price>view.ask):
            return 1
        elif(true_price<view.bid):
            return -1
        else:
            return 0
        # 3. if v < bid: return -1 (sell)
        # 4. otherwise return 0


class LateInformedTrader(Trader):
    """Informed, but his true-price tip is delay ticks old. Trades it against live quotes."""
    kind = "informed_late"

    def __init__(self, delay=3):
        # delay : how many ticks old the true price is when this trader sees it
        self.delay = delay

    def decide(self, view, rng):
        """Return +1 (buy at the ask), -1 (sell at the bid) or 0 (do nothing)."""
        # 1. the true price as it was `delay` ticks ago (old information)
        old_price = view.market.value(self.delay)
        # 2. buy if the old price is already above today's ask
        if old_price > view.ask:
            return 1
        # 3. sell if the old price is already below today's bid
        if old_price < view.bid:
            return -1
        # 4. otherwise nothing to gain
        return 0


class MomentumTrader(Trader):
    """Follows the mid-price move over the last window ticks if it exceeds threshold."""
    kind = "momentum"

    def __init__(self, window=5, threshold=0.10):
        self.window = window        # how many ticks to look back
        self.threshold = threshold  # smallest move he reacts to

    def decide(self, view, rng):
        """Return +1 (buy at the ask), -1 (sell at the bid) or 0 (do nothing)."""
        # view : tick, bid, ask, public mid-price history, market
        # 1. if fewer than window + 1 mids exist yet, return 0
        if(len(view.mid_history)<self.window+1):
            return 0
        # 2. move = mid now - mid `window` ticks ago
        move = view.mid_history[-1] - view.mid_history[-self.window-1]
        
        # 3. buy if move > threshold, sell if move < -threshold, else 0
        if(move>self.threshold):
            return 1
        elif(move<-self.threshold):
            return -1
        else:
            return 0


class MeanReversionTrader(Trader):
    """Bets against the mid-price move over the last window ticks (mirror of momentum)."""
    kind = "mean_reversion"

    def __init__(self, window=5, threshold=0.10):
        self.window = window        # how many ticks to look back
        self.threshold = threshold  # smallest move he reacts to

    def decide(self, view, rng):
        """Return +1 (buy at the ask), -1 (sell at the bid) or 0 (do nothing)."""
        # view : tick, bid, ask, public mid-price history, market
        # 1. if fewer than window + 1 mids exist yet, return 0
        if(len(view.mid_history)<self.window+1):
            return 0
        # 2. move = mid now - mid `window` ticks ago
        move = view.mid_history[-1] - view.mid_history[-self.window-1]
        # 3. sell if move > threshold, buy if move < -threshold, else 0
        if(move<-self.threshold):
            return 1
        elif(move>self.threshold):
            return -1
        else:
            return 0


class ToxicFlowTrader(Trader):
    """Knows a news jump is coming. Trades the tick before it, in the jump's direction."""
    kind = "toxic"

    def __init__(self, size=1):
        self.size = size  # how big he trades (the simulation has no sizes yet)

    def decide(self, view, rng):
        """Return +1 (buy at the ask), -1 (sell at the bid) or 0 (do nothing)."""
        # the jump tick and size are read from the market, so they can never disagree
        if view.tick + 1 == view.market.jump_tick:
            if view.market.jump_size > 0:
                return +1
            else:
                return -1
        else:
            return 0


class StaleQuoteHFT(Trader):
    """Very fast. Hits a quote the moment it is off from the true price by more than min_edge."""
    kind = "hft"

    def __init__(self, min_edge=0.05):
        self.min_edge = min_edge  # smallest profit worth taking

    def decide(self, view, rng):
        """Return +1 (buy at the ask), -1 (sell at the bid) or 0 (do nothing)."""
        true_price = view.market.value(0)
        # buy if the true price is above the ask by more than min_edge
        if true_price - view.ask > self.min_edge:
            return 1
        # sell if the true price is below the bid by more than min_edge
        if view.bid - true_price > self.min_edge:
            return -1
        # quotes are fresh: do nothing
        return 0


class NoiseNewsTrader(Trader):
    """Trades in random-direction bursts. The news carries no information about the true price."""
    kind = "noise_news"

    def __init__(self, burst_prob=0.02, burst_length=5):
        self.burst_prob = burst_prob      # chance a burst starts on a quiet tick
        self.burst_length = burst_length  # trades in one burst
        self.burst_left = 0               # trades left in the current burst (0 = quiet)
        self.burst_side = 0               # +1 or -1: direction of the current burst

    def decide(self, view, rng):
        """Return +1 (buy at the ask), -1 (sell at the bid) or 0 (do nothing)."""
        if self.burst_left > 0:
            self.burst_left -= 1
            return self.burst_side
        if rng.random() < self.burst_prob:
            self.burst_side = 1 if rng.random() < 0.5 else -1
            self.burst_left = self.burst_length - 1  # this tick is the first trade
            return self.burst_side
        return 0

