"""
Household charts (matplotlib / seaborn).
Every function RETURNS the figure (nothing is shown or saved unless you pass save_path),
so the website can draw it with st.pyplot(fig) and run_analysis.py can save it as PNG.
"""
import matplotlib
matplotlib.use("Agg")                       # no pop-up windows
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from cycler import cycler

TEAL, NAVY = "#14B8A6", "#0B2545"
sns.set_theme(style="whitegrid")
plt.rcParams["axes.prop_cycle"] = cycler(color=[TEAL, NAVY, "#F59E0B", "#6366F1"])

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _done(fig, save_path=None):
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return fig


def plot_daily_consumption(daily_data, save_path=None):
    fig, ax = plt.subplots(figsize=(15, 6))
    ax.plot(daily_data["Date"], daily_data["Daily_Energy_kWh"], label="Daily Consumption", alpha=0.5)
    ax.plot(daily_data["Date"], daily_data["7_Day_Average"], label="7-Day Rolling Average", linewidth=2)
    year = daily_data["Date"].dt.year.mode()[0]
    ax.set(title=f"Daily Household Energy Consumption - {year}", xlabel="Date", ylabel="Energy Consumption (kWh)")
    ax.legend()
    ax.grid(alpha=0.3)
    return _done(fig, save_path)


def plot_hourly_consumption(hourly_data, save_path=None):
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(hourly_data["Hour"], hourly_data["Average_Energy_kWh"], marker="o", linewidth=2)
    ax.set(title="Average Household Energy Consumption by Hour", xlabel="Hour of the Day",
           ylabel="Average Energy per 30-min Reading (kWh)", xticks=range(24))
    ax.grid(alpha=0.3)
    return _done(fig, save_path)


def plot_weekly_comparison(weekly_summary, save_path=None):
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=weekly_summary, x="Day_Type", y="Daily_Energy_kWh", ax=ax, color=TEAL)
    ax.set(title="Average Daily Energy: Weekday vs Weekend", xlabel="Day Type",
           ylabel="Average Daily Consumption (kWh)")
    return _done(fig, save_path)


def plot_monthly_consumption(monthly_data, save_path=None):
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(monthly_data["Month"], monthly_data["Total_Energy_kWh"], marker="o", linewidth=2)
    year = monthly_data["Month"].dt.year.mode()[0]
    ax.set(title=f"Monthly Household Energy Consumption - {year}", xlabel="Month",
           ylabel="Total Energy Consumption (kWh)")
    ax.set_xticks(monthly_data["Month"])
    ax.set_xticklabels(monthly_data["Month"].dt.strftime("%b"))
    ax.grid(alpha=0.3)
    return _done(fig, save_path)


def plot_seasonal_consumption(seasonal_summary, save_path=None):
    order = ["Winter", "Summer", "Monsoon", "Post-Monsoon"]       # chronological
    s = seasonal_summary.copy()
    s["Season"] = pd.Categorical(s["Season"], categories=order, ordered=True)
    s = s.sort_values("Season")
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=s, x="Season", y="Average_Daily_Energy_kWh", ax=ax, color=TEAL)
    ax.set(title="Average Daily Energy Consumption by Season", xlabel="Season",
           ylabel="Average Daily Consumption (kWh)")
    return _done(fig, save_path)


def plot_consumption_distribution(data, save_path=None):
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.histplot(data=data, x="Total_Power_W", bins=40, kde=True, ax=ax, color=TEAL)
    ax.set(title="Distribution of Household Power Consumption", xlabel="Total Household Power (W)",
           ylabel="Number of Readings")
    return _done(fig, save_path)


def plot_power_boxplot(data, save_path=None):
    fig, ax = plt.subplots(figsize=(10, 4))
    sns.boxplot(x=data["Total_Power_W"], ax=ax, color=TEAL)
    ax.set(title="Household Power Consumption - Box Plot", xlabel="Total Household Power (W)")
    return _done(fig, save_path)


def plot_daily_calendar(daily_data, save_path=None):
    d = daily_data.copy()
    d["Month"], d["Day"] = d["Date"].dt.month, d["Date"].dt.day
    pivot = d.pivot(index="Day", columns="Month", values="Daily_Energy_kWh")
    fig, ax = plt.subplots(figsize=(15, 10))
    sns.heatmap(pivot, cmap="YlGnBu", linewidths=0.5, linecolor="white", ax=ax,
                cbar_kws={"label": "Daily Energy Consumption (kWh)", "shrink": 0.8})
    year = d["Date"].dt.year.mode()[0]
    ax.set_title(f"Daily Household Energy Consumption Calendar - {year}", fontsize=15, fontweight="bold")
    ax.set(xlabel="Month", ylabel="Day of Month")
    ax.set_xticklabels([MONTHS[m - 1] for m in pivot.columns], rotation=0)
    return _done(fig, save_path)
