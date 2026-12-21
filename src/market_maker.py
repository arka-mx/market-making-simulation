class MarketMaker:
    """One market maker. It never sees the true price."""

    def __init__(self, p0=100.0, half_spread=0.10, alpha=0.03, gamma=0.01):
        # p0          : starting guess of the price (= the market's starting price)
        # half_spread : distance from the centre price to the bid, and to the ask
        # alpha       : how much the guess moves after each trade (0 = fixed market maker)
        # gamma       : how much quotes shift per share of inventory (0 = fixed market maker)
        self.fair = p0
        self.half_spread = half_spread
        self.alpha = alpha
        self.gamma = gamma
        self.cash = 0.0
        self.inventory = 0

    def quotes(self):
        # TODO: reservation price = fair - gamma * inventory   (Avellaneda-Stoikov idea)
        self.reservation_price = self.fair - self.gamma*self.inventory
        # TODO: return (reservation - half_spread, reservation + half_spread)
        return (self.reservation_price - self.half_spread, self.reservation_price+self.half_spread)
        

    def on_trade(self, side, price):
        # side = +1: a trader bought from us; side = -1: a trader sold to us
        # TODO: update inventory and cash
        if(side==1):
            self.inventory -=1
            self.cash+=price
        else:
            self.inventory+=1
            self.cash-=price
        # TODO: nudge fair up after a buy, down after a sell   (Glosten-Milgrom idea)
        self.fair += self.alpha * side

    def mark_to_market(self, true_price):
        # TODO: return cash + inventory * true_price
        return self.cash + self.inventory*true_price
        
        
