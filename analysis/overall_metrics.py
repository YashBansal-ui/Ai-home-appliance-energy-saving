
def calculate_overall_metrics(data):

    total_energy = data["Energy_kWh"].sum()

    total_days = data["timestamp"].dt.date.nunique()

    metrics = {
        "Total Energy (kWh)": round(total_energy, 2),

        "Average Daily Energy (kWh)": round(
            total_energy / total_days, 2
        ),

        "Average Power (W)": round(
            data["Total_Power_W"].mean(), 2
        ),

        "Peak Power (W)": round(
            data["Total_Power_W"].max(), 2
        ),

        "Minimum Power (W)": round(
            data["Total_Power_W"].min(), 2
        ),

        "Total Readings": len(data),

        "Total Days": total_days
    }

    return metrics
