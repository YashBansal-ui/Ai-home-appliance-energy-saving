import pandas as pd


def appliance_anomaly_analysis(data):
    """Count of labelled anomaly readings per appliance. Empty if the file has no label columns."""
    if "Anomaly_Flag" not in data.columns:
        return pd.DataFrame(columns=["Anomaly_Count"])

    anomaly_data = data[data["Anomaly_Flag"] == 1]
    return (
        anomaly_data["Anomaly_Appliance"]
        .fillna("Not Specified")
        .value_counts()
        .to_frame(name="Anomaly_Count")
    )
