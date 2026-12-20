import pandas as pd


def create_data_quality_report(data, appliance_columns):
    has_labels = {"Anomaly_Flag", "Anomaly_Appliance"} <= set(data.columns)

    # Statistical outliers using IQR on total power
    q1 = data["Total_Power_W"].quantile(0.25)
    q3 = data["Total_Power_W"].quantile(0.75)
    upper_bound = q3 + 1.5 * (q3 - q1)
    statistical_outliers = (data["Total_Power_W"] > upper_bound).sum()

    year = int(data["timestamp"].dt.year.mode()[0])
    valid_dates = pd.to_datetime(
        {"year": year, "month": data["Month"], "day": data["Date"]}, errors="coerce"
    )
    n_days = data["timestamp"].dt.date.nunique()

    report = {
        "Total rows": len(data),
        "Total columns": len(data.columns),
        "Unique Reading IDs": data["Reading_ID"].nunique(),
        "Unique timestamps": data["timestamp"].nunique(),
        "Expected readings": n_days * 48,
        "Actual readings": len(data),
        "Duplicate rows": data.duplicated().sum(),
        "Duplicate Reading IDs": data["Reading_ID"].duplicated().sum(),
        "Duplicate timestamps": data["timestamp"].duplicated().sum(),
        "Invalid months": (~data["Month"].between(1, 12)).sum(),
        "Invalid weekdays": (~data["day"].between(1, 7)).sum(),
        "Invalid hours": (~data["hour"].between(1, 24)).sum(),
        "Invalid minutes": (~data["minute"].isin([0, 1])).sum(),
        "Invalid calendar dates": valid_dates.isna().sum(),
        "Negative appliance readings": (data[appliance_columns] < 0).sum().sum(),
        "Missing appliance readings": data[appliance_columns].isna().sum().sum(),
        "Statistical outliers": statistical_outliers,
    }
    if has_labels:
        report["Missing anomaly labels"] = data["Anomaly_Appliance"].isna().sum()
        report["Flagged readings without labels"] = (
            (data["Anomaly_Flag"] == 1) & data["Anomaly_Appliance"].isna()).sum()
        report["Normal readings with labels"] = (
            (data["Anomaly_Flag"] == 0) & data["Anomaly_Appliance"].notna()).sum()

    return pd.DataFrame(report.items(), columns=["Quality Check", "Result"])
