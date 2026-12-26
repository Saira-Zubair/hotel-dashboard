"""One function per chart. Each takes the filtered data and returns a figure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

COLORS = ["#8C7355", "#2F3E46", "#A3A895", "#C9B8A0", "#6B705C", "#D8D3C8"]
sns.set_theme(style="white", palette=COLORS, rc={
    "figure.facecolor": "#FAF9F6", "axes.facecolor": "#FAF9F6", "savefig.facecolor": "#FAF9F6",
    "axes.edgecolor": "#CFC8BB", "text.color": "#2B2A28", "axes.labelcolor": "#6F6A61",
    "xtick.color": "#6F6A61", "ytick.color": "#6F6A61", "axes.titlesize": 13, "axes.titlepad": 16})


def _fig(title, xlabel="", ylabel=""):
    fig, ax = plt.subplots(figsize=(7, 4.6))
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    return fig, ax


def _done(fig):
    sns.despine(fig=fig)
    fig.tight_layout()
    return fig


def pie(df):
    fig, ax = _fig("Bookings by market segment")
    counts = df["market_segment"].value_counts()
    top = counts.head(5)
    if len(counts) > 5:
        top.loc["Other"] = counts.iloc[5:].sum()
    wedges, _ = ax.pie(top, colors=COLORS, startangle=90, wedgeprops={"width": 0.38, "edgecolor": "#FAF9F6"})
    labels = [f"{name}  {value / top.sum():.0%}" for name, value in top.items()]
    ax.legend(wedges, labels, frameon=False, loc="center left", bbox_to_anchor=(1, 0.5))
    return _done(fig)


def histogram(df):
    fig, ax = _fig("Lead time distribution", "Days booked in advance", "Bookings")
    sns.histplot(df["lead_time"], bins=40, ax=ax)
    return _done(fig)


def line(df):
    fig, ax = _fig("Monthly bookings", "Arrival month", "Bookings")
    monthly = df.groupby([df["arrival_date"].dt.to_period("M"), "hotel"]).size().unstack(fill_value=0)
    for name in monthly:
        ax.plot(monthly.index.to_timestamp(), monthly[name], marker="o", label=name)
    ax.legend()
    fig.autofmt_xdate()
    return _done(fig)


def bar(df):
    fig, ax = _fig("Average daily rate by market segment", "Average daily rate (EUR)", "Segment")
    means = df.groupby("market_segment")["adr"].mean().sort_values(ascending=False)
    sns.barplot(x=means.values, y=means.index, color=COLORS[0], ax=ax)
    return _done(fig)


def scatter(df):
    fig, ax = _fig("Lead time vs daily rate", "Lead time (days)", "Daily rate (EUR)")
    sample = df.sample(min(len(df), 3000), random_state=1)
    sns.scatterplot(data=sample, x="lead_time", y="adr", hue="hotel", s=14, alpha=0.6, ax=ax)
    return _done(fig)


def box(df):
    fig, ax = _fig("Daily rate spread by hotel", "Hotel", "Daily rate (EUR)")
    sns.boxplot(data=df, x="hotel", y="adr", hue="hotel", legend=False, ax=ax)
    return _done(fig)


def heatmap(df):
    num = df.select_dtypes("number")
    num = num.loc[:, num.nunique() > 1]
    fig, ax = plt.subplots(figsize=(12, 8))
    corr = num.corr()
    sns.heatmap(corr, mask=np.triu(np.ones_like(corr, dtype=bool), 1), cmap=sns.diverging_palette(200, 40, s=40, as_cmap=True),
                center=0, annot=True, fmt=".1f", annot_kws={"size": 7}, ax=ax)
    ax.set(title="Correlation between numerical columns", xlabel="Feature", ylabel="Feature")
    return _done(fig)


def area(df):
    fig, ax = _fig("Cumulative revenue over time", "Arrival date", "Revenue (million EUR)")
    daily = df.groupby(["arrival_date", "hotel"])["revenue"].sum().unstack(fill_value=0)
    total = daily.cumsum() / 1e6
    ax.stackplot(total.index, total.T.values, labels=total.columns, colors=COLORS)
    ax.legend(loc="upper left")
    fig.autofmt_xdate()
    return _done(fig)


def count(df):
    fig, ax = _fig("Bookings by customer type and status", "Customer type", "Bookings")
    data = df.assign(status=df["is_canceled"].map({0: "Kept", 1: "Canceled"}))
    sns.countplot(data=data, x="customer_type", hue="status", ax=ax)
    ax.tick_params(axis="x", rotation=15)
    return _done(fig)


def violin(df):
    fig, ax = _fig("Length of stay by hotel (up to 14 nights)", "Hotel", "Nights")
    sns.violinplot(data=df[df["total_nights"] <= 14], x="hotel", y="total_nights",
                   hue="hotel", legend=False, cut=0, ax=ax)
    return _done(fig)
