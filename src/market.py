import numpy as np


class Market:
    """Hidden true price that moves every tick."""

    def __init__(self, p0=100.0, step_size=0.10,seed=None, jump_tick=None, jump_size=0.0,impact_gamma = 0.0,temp_impact = 0.0,temp_decay = 0.9):
        # p0        : starting true price
        # step_size : how far the price moves in one tick (the volatility dial)
        # seed      : fixed seed, so every run gives the same price path
        # jump_tick : tick at which one news jump happens (None = no jump)
        # jump_size : how far the jump pushes the price (+ up, - down)
        self.price = p0
        self.step_size = step_size
        self.rng = np.random.default_rng(seed)
        self.history = [p0]
        self.jump_tick = jump_tick
        self.jump_size = jump_size
        self.impact_gamma = impact_gamma
        self.temp_decay = temp_decay
        self.temp_impact = temp_impact
        self.temp = 0.0

    def step(self):
        # TODO: price += sigma * normal noise
        fade = (1-self.temp_decay)*self.temp
        self.price = self.price - fade   # take that part back out of the price
        self.temp = self.temp - fade     # less temporary push is left
        self.price = self.price + self.step_size*self.rng.normal(0,1)
        # the step about to be made belongs to tick len(history) - 1, the same tick number the loop uses
        if self.jump_tick is not None and len(self.history) - 1 == self.jump_tick:
            self.price = self.price + self.jump_size
        # TODO: append the new price to history and return it
        self.history.append(self.price)
        return self.price

    def value(self, lag=0):
        # TODO: return the true price as it was `lag` ticks ago
        #       (informed traders with delay use this)
        index = max(0,len(self.history)-1-lag)
        true_price = self.history[index]
        return true_price
    
    def permanent_impact(self,side):
        market_impacted_price = self.price + self.impact_gamma*side + self.temp_impact*side
        self.temp += self.temp_impact*side   # remember it so step() can fade it
        self.history[-1] = market_impacted_price
        self.price = market_impacted_price
        
