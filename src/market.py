import numpy as np


class Market:
    """Hidden true price that moves every tick."""

    def __init__(self, p0=100.0, step_size=0.10, seed=None):
        # p0        : starting true price
        # step_size : how far the price moves in one tick (the volatility dial)
        # seed      : fixed seed, so every run gives the same price path
        self.price = p0
        self.step_size = step_size
        self.rng = np.random.default_rng(seed)
        self.history = [p0]

    def step(self):
        # TODO: price += sigma * normal noise
        self.price = self.price + self.step_size*self.rng.normal(0,1)
        # TODO: with probability jump_prob, add +/- jump_size (news)
        # TODO: append the new price to history and return it
        self.history.append(self.price)
        return self.price

    def value(self, lag=0):
        # TODO: return the true price as it was `lag` ticks ago
        #       (informed traders with delay use this)
        index = max(0,len(self.history)-1-lag)
        true_price = self.history[index]
        return true_price
        
