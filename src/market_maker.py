import math


class MarketMaker:
    """One market maker. It never sees the true price."""

    def __init__(self, p0=100.0, half_spread=0.10, alpha=0.03, gamma=0.01, sigma=0.10, k=6.0,window = 20,widen = 0.02, trade_cost=0.0):
        # p0          : starting guess of the price (= the market's starting price)
        # half_spread : distance from the centre price to the bid, and to the ask
        # alpha       : how much the guess moves after each trade (0 = fixed market maker)
        # gamma       : how much quotes shift per share of inventory (0 = fixed market maker)
        # sigma       : volatility the maker assumes (price move per tick)
        # k           : order book depth, a fixed number (bigger k = tighter spread)
        self.fair = p0
        self.half_spread = half_spread
        self.alpha = alpha
        self.gamma = gamma
        self.trade_cost = trade_cost  # what the maker pays on every trade (fees etc.)
        self.sigma = sigma
        self.k = k
        self.cash = 0.0
        self.window = window
        self.widen = widen
        self.inventory = 0
        self.recent_sides = []

    def quotes(self):
        # TODO: reservation price = fair - gamma * inventory   (Avellaneda-Stoikov idea)
        self.reservation_price = self.fair - self.gamma*self.inventory
        imbalance = abs(sum(self.recent_sides))/self.window
        
            
        # Avellaneda-Stoikov spread with T - t = 1:  gamma*sigma^2 + (2/gamma)*ln(1 + gamma/k)
        # gamma = 0 (the fixed market maker) keeps the constant half_spread
        if self.gamma > 0:
            spread = self.gamma*self.sigma**2 + (2/self.gamma)*math.log(1 + self.gamma/self.k)
            self.half_spread = spread/2 + self.widen*imbalance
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
        self.cash -= self.trade_cost  # paid on every trade, buy or sell
        self.fair += self.alpha * side
        self.recent_sides.append(side)
        if(len(self.recent_sides) > self.window):
            self.recent_sides.pop(0)

    def mark_to_market(self, true_price):
        # TODO: return cash + inventory * true_price
        return self.cash + self.inventory*true_price
        
        
