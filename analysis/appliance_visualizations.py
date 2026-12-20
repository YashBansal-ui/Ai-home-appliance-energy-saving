"""Appliance charts (matplotlib / seaborn). Same rules as visualizations.py: they return the figure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from .visualizations import TEAL, _done


def plot_appliance_comparison(summary, save_path=None):
    # FIX: the old chart plotted Total_Energy_kWh but was titled / labelled "Average Power (W)".
    fig, ax = plt.subplots(figsize=(14, 6))
    summary["Total_Energy_kWh"].plot(kind="bar", ax=ax, color=TEAL)
    ax.set(title="Appliance-wise Energy Consumption", xlabel="Appliance", ylabel="Total Energy (kWh)")
    ax.tick_params(axis="x", rotation=75)
    ax.grid(axis="y")
    return _done(fig, save_path)


def plot_usage_frequency(frequency, save_path=None):
    fig, ax = plt.subplots(figsize=(14, 6))
    frequency["Usage_Percentage"].plot(kind="bar", ax=ax, color=TEAL)
    ax.set(title="Appliance Usage Frequency", xlabel="Appliance", ylabel="Active Readings (%)")
    ax.tick_params(axis="x", rotation=75)
    ax.grid(axis="y")
    return _done(fig, save_path)


def plot_hourly_appliance(hourly_patterns, appliance, save_path=None):
    if appliance not in hourly_patterns.columns:
        return None
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(hourly_patterns.index - 1, hourly_patterns[appliance], marker="o")       # hour 1-24 -> 0-23
    ax.set(title=f"Hourly Load Pattern - {appliance}", xlabel="Hour of Day", ylabel="Average Power (W)",
           xticks=range(24))
    ax.grid(True)
    return _done(fig, save_path)


def plot_correlation_heatmap(correlation_matrix, save_path=None):
    fig, ax = plt.subplots(figsize=(16, 12))
    sns.heatmap(correlation_matrix, cmap="coolwarm", center=0, annot=False, ax=ax)
    ax.set_title("Appliance Correlation Heatmap")
    return _done(fig, save_path)


def plot_anomaly_summary(anomaly_summary, save_path=None):
    if anomaly_summary.empty:
        return None
    fig, ax = plt.subplots(figsize=(12, 5))
    anomaly_summary["Anomaly_Count"].plot(kind="bar", ax=ax, color=TEAL)
    ax.set(title="Anomaly Records by Appliance", xlabel="Appliance", ylabel="Number of Anomaly Records")
    ax.tick_params(axis="x", rotation=60)
    return _done(fig, save_path)


def create_appliance_comparison_table(appliance_summary):
    # FIX: the old version sorted by "Average_Load", a column that does not exist (KeyError).
    table = appliance_summary[["Average_Load_W", "Maximum_Load_W", "Minimum_Load_W"]].copy()
    return table.sort_values(by="Average_Load_W", ascending=False).round(2)
