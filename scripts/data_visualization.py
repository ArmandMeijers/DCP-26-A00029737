'''
Author: Armand Meijers
Date: 2026-11-27
Description: interprets and creates visualizations for the data.
'''

#imports
import sqlite3
import pandas as pd
from matplotlib.figure import Figure

#loads sql table and calls query
def load_sales(db_path):
    connection = sqlite3.connect(db_path)
    try:
        return pd.read_sql("SELECT * FROM monster_sales", connection, parse_dates=["Date"])
    finally:
        connection.close()

def plot_flavour_quantity_over_time(df, ax):
    # Count orders by day and flavour then keeps a running total for each flavour.
    daily_counts = (
        df.groupby([pd.Grouper(key="Date", freq="D"), "MonsterType"])
          .size()
          .unstack(fill_value=0)
          .sort_index()
    )

    # Include days with no sales so each line stays flat between sale dates.
    dates = pd.date_range(daily_counts.index.min(), daily_counts.index.max(), freq="D")
    daily_counts = daily_counts.reindex(dates, fill_value=0)
    cumulative_counts = daily_counts.cumsum()

    cumulative_counts.plot(ax=ax, markersize=3)

    ax.tick_params(axis="x", labelrotation=30)
    ax.set(
        xlabel="Sale date",
        ylabel="Cumulative number of orders",
    )
    ax.legend(title="Flavour")


#plots daily sales per day
def plot_daily_sales(df, ax):
    #get data
    revenue = df.resample("D", on="Date")["Price"].sum()
    #plot data anbd how
    ax.plot(revenue.index, revenue, marker="o", markersize=3)
    ax.tick_params(axis="x", labelrotation=30)
    #labels
    ax.set(xlabel="Sale date", ylabel="Total sales (€)")

#plots number of sales per monster flavour
def plot_flavour_comparison(df, ax):
    counts = df.groupby("MonsterType").size().sort_values(ascending=False, kind="stable")
    bars = ax.barh(counts.index, counts)
    ax.invert_yaxis()
    ax.bar_label(bars, padding=3)
    ax.margins(x=0.12)
    ax.set(xlabel="Number of orders", ylabel="Flavour")

#plots total spend per day and ranks top 10 days from most to least
def plot_most_expensive_days(df, ax):
    totals = df.groupby("Date")["Price"].sum().nlargest(10)
    bars = ax.barh(totals.index.strftime("%d %b %Y"), totals)
    ax.invert_yaxis()
    ax.bar_label(bars, fmt="€%.2f", padding=3)
    ax.margins(x=0.18)
    ax.set(xlabel="Total spend (€)", ylabel="Sale date")

#plots to compare on brand to off brand products purchased
def plot_brand_comparison(df, ax):
    groups = df["OnBrand"].map({"Yes": "On-brand", "No": "Off-brand"}).fillna("Unknown")
    labels = ["On-brand", "Off-brand"]
    if groups.eq("Unknown").any():
        labels.append("Unknown")
    counts = groups.value_counts().reindex(labels, fill_value=0)
    bars = ax.bar(counts.index, counts)
    ax.bar_label(bars, padding=3)
    ax.margins(y=0.15)
    ax.set(ylabel="Number of orders")

#plots price distrabution 
def plot_price_distribution(df, ax):
    ax.hist(df["Price"], bins=10, edgecolor="white")
    ax.set(xlabel="Price (€)", ylabel="Number of orders")

#scatterplot of time to date purchases
def plot_time_by_day(df, ax):
    hours = pd.to_timedelta(df["Time"]).dt.total_seconds() / 3600
    ax.scatter(df["Date"], hours, alpha=0.7)
    ax.tick_params(axis="x", labelrotation=30)
    ticks = range(0, 25, 3)
    ax.set_yticks(ticks, [f"{hour:02d}:00" for hour in ticks])
    ax.set(ylim=(0, 24), xlabel="Sale date", ylabel="Time of day")


#calls all plot functions and creates figures, returning plotted figures
def create_sales_figures(df):
    #calls all plotting functions
    charts = {
        "Flavour Quantity": plot_flavour_quantity_over_time,
        "Daily sales": plot_daily_sales,
        "Popular flavours": plot_flavour_comparison,
        "Top 10 days": plot_most_expensive_days,
        "Brand comparison": plot_brand_comparison,
        "Price distribution": plot_price_distribution,
        "Purchase times": plot_time_by_day,
    }
    
    figures = {}
    
    #saves figures in list
    for title, plot in charts.items():
        figure = Figure(figsize=(8, 4), layout="constrained")
        ax = figure.add_subplot()
        ax.set_title(title)
        if df.empty:
            ax.text(0.5, 0.5, "No sales recorded", ha="center", va="center",
                    transform=ax.transAxes)
            ax.set_axis_off()
        else:
            plot(df, ax)
        figures[title] = figure
        
    #return figures
    return figures
