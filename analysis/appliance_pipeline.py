from .consumption import (
    appliance_consumption_analysis,
    appliance_usage_frequency
)

from .patterns import (
    appliance_hourly_patterns,
    appliance_daily_patterns,
    appliance_correlation_analysis
)

from .anomalies import appliance_anomaly_analysis


def run_appliance_analysis(data, appliance_columns):

    results = {}

    results["appliance_columns"] = appliance_columns

    results["consumption"] = (
        appliance_consumption_analysis(
            data, appliance_columns
        )
    )

    results["frequency"] = (
        appliance_usage_frequency(
            data, appliance_columns
        )
    )

    results["hourly_patterns"] = (
        appliance_hourly_patterns(
            data, appliance_columns
        )
    )

    results["daily_patterns"] = (
        appliance_daily_patterns(
            data, appliance_columns
        )
    )

    results["correlation"] = (
        appliance_correlation_analysis(
            data, appliance_columns
        )
    )

    results["anomalies"] = (
        appliance_anomaly_analysis(data)
    )

    return results