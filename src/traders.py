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


# Still to write (notebooks 06 to 10):
# ToxicFlowTrader, SlowTrader, StaleQuoteHFTTrader, ParentOrderTrader, NoiseNewsTrader
