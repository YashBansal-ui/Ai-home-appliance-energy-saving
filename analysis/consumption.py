import pandas as pd


def appliance_consumption_analysis(data, appliance_columns):

    summary = pd.DataFrame({
        "Average_Load_W": data[appliance_columns].mean(),
        "Total_Energy_kWh": (
            data[appliance_columns].sum() * 0.5 / 1000
        ),
        "Maximum_Load_W": data[appliance_columns].max(),
        "Minimum_Load_W": data[appliance_columns].min()
    })

    return summary.sort_values(
        by="Total_Energy_kWh",
        ascending=False
    )

def appliance_usage_frequency(data, appliance_columns):

    active_count = (data[appliance_columns] > 0).sum()

    usage_percentage = (
        active_count / len(data)
    ) * 100

    frequency = pd.DataFrame({
        "Active_Readings": active_count,
        "Usage_Percentage": usage_percentage
    })

    return frequency.sort_values(
        by="Active_Readings",
        ascending=False
    )