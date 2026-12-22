"""
Optional step of the Update button: exports every analysis table (CSV) and chart (PNG) to analysis/Output/.
Run by hand with:   python -m analysis.run_analysis      (from the project folder)
"""
from pathlib import Path
import pandas as pd
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]

#sys.path.insert(0, str(PROJECT_DIR))

#from prediction.Data_prepare import DATA_FILE
from prediction.Data_prepare import DATA_FILE
from .preprocessing import preprocess_data
from .daily_analysis import create_daily_analysis
from .time_analysis import create_hourly_analysis, create_weekly_analysis
from .monthly_analysis import create_monthly_analysis
from .seasonal_analysis import create_seasonal_analysis
from .data_quality import create_data_quality_report
from .overall_metrics import calculate_overall_metrics
from .appliance_pipeline import run_appliance_analysis
from . import visualizations as viz
from . import appliance_visualizations as aviz

OUT = Path(__file__).resolve().parent / "Output"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data, apps = preprocess_data(pd.read_csv(DATA_FILE))

    metrics = calculate_overall_metrics(data)
    daily = create_daily_analysis(data)
    hourly = create_hourly_analysis(data)
    _, weekly = create_weekly_analysis(data)
    monthly = create_monthly_analysis(data)
    _, seasonal = create_seasonal_analysis(data)
    res = run_appliance_analysis(data, apps)

    # ---- tables
    data.to_csv(OUT / "processed_data.csv", index=False)
    pd.DataFrame(list(metrics.items()), columns=["Metric", "Value"]).to_csv(OUT / "overall_metrics.csv", index=False)
    for name, df in {"daily_analysis": daily, "hourly_analysis": hourly, "weekly_analysis": weekly,
                     "monthly_analysis": monthly, "seasonal_analysis": seasonal,
                     "data_quality_report": create_data_quality_report(data, apps)}.items():
        df.to_csv(OUT / f"{name}.csv", index=False)
    for name, key in {"appliance_consumption": "consumption", "appliance_frequency": "frequency",
                      "appliance_hourly_patterns": "hourly_patterns", "appliance_daily_patterns": "daily_patterns",
                      "appliance_correlation": "correlation", "appliance_anomalies": "anomalies"}.items():
        res[key].to_csv(OUT / f"{name}.csv")

    # ---- charts
    viz.plot_daily_consumption(daily, OUT / "daily_consumption.png")
    viz.plot_hourly_consumption(hourly, OUT / "hourly_consumption.png")
    viz.plot_weekly_comparison(weekly, OUT / "weekly_comparison.png")
    viz.plot_monthly_consumption(monthly, OUT / "monthly_consumption.png")
    viz.plot_seasonal_consumption(seasonal, OUT / "seasonal_consumption.png")
    viz.plot_consumption_distribution(data, OUT / "consumption_distribution.png")
    viz.plot_power_boxplot(data, OUT / "power_boxplot.png")
    viz.plot_daily_calendar(daily, OUT / "dailycalendar.png")
    aviz.plot_appliance_comparison(res["consumption"], OUT / "appliance_comparison.png")
    aviz.plot_usage_frequency(res["frequency"], OUT / "appliance_usage_frequency.png")
    aviz.plot_correlation_heatmap(res["correlation"], OUT / "appliance_correlation.png")
    aviz.plot_anomaly_summary(res["anomalies"], OUT / "appliance_anomalies.png")

    print("Analysis exported to", OUT)
    for k, v in metrics.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
