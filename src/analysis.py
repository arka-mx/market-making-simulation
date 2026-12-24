import matplotlib.pyplot as plt


def edge_by_trader(trades):
    """One row per trader type: how many trades, and what the market maker made or lost on them."""
    table = trades.groupby("trader").agg(
        n_trades=("mm_edge", "size"),        # number of trades with this type
        total_edge=("mm_edge", "sum"),       # market maker's total gain or loss
        avg_edge=("mm_edge", "mean"),        # gain or loss per trade, at the time of the trade
        avg_markout=("markout", "mean"),     # the same, judged a few ticks later
    )
    return table.sort_values("total_edge")   # most costly trader type first


def plot_results(trades, ticks):
    """Three plots for one run: profit over time, inventory over time, total edge by trader type."""
    fig, ax = plt.subplots(1, 3, figsize=(16, 5))

    ax[0].plot(ticks["tick"], ticks["pnl"])
    ax[0].axhline(0, color="grey", lw=1)
    ax[0].set_title("Profit over time")
    ax[0].set_xlabel("tick")

    ax[1].plot(ticks["tick"], ticks["inventory"], color="darkorange")
    ax[1].axhline(0, color="grey", lw=1)
    ax[1].set_title("Inventory over time")
    ax[1].set_xlabel("tick")

    total = edge_by_trader(trades)["total_edge"]
    colors = ["#c0504d" if value < 0 else "#2f6db5" for value in total]  # red = loss, blue = gain
    ax[2].barh(total.index, total.values, color=colors)
    ax[2].axvline(0, color="grey", lw=1)
    ax[2].set_title("Total edge by trader type")

    fig.tight_layout()
    return fig
