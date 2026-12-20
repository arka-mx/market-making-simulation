class Market:
    """Hidden true price that moves every tick."""

    def __init__(self, p0=100.0, sigma=0.05, jump_prob=0.01, jump_size=0.5, seed=None):
        # TODO: store parameters, create a numpy random generator from seed,
        #       keep self.price and self.history = [p0]
        pass

    def step(self):
        # TODO: price += sigma * normal noise
        # TODO: with probability jump_prob, add +/- jump_size (news)
        # TODO: append the new price to history and return it
        pass

    def value(self, lag=0):
        # TODO: return the true price as it was `lag` ticks ago
        #       (informed traders with delay use this)
        pass
