def appliance_hourly_patterns(data, appliance_columns):

    hourly_pattern = data.groupby("hour")[
        appliance_columns
    ].mean()

    return hourly_pattern


def appliance_daily_patterns(data, appliance_columns):

    daily_pattern = data.groupby(
        data["timestamp"].dt.date
    )[appliance_columns].mean()

    return daily_pattern


def appliance_correlation_analysis(data, appliance_columns):

    correlation_matrix = data[
        appliance_columns
    ].corr()

    return correlation_matrix