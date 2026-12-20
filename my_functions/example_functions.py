"""
Example of a function that shows up in the 'Analysis Lab' page automatically.

Rules
  * the FIRST parameter must be called `data`  (the website passes your processed readings:
    columns Month, day, hour, minute, Date, <appliance columns in W>, timestamp, Total_Power_W, Energy_kWh)
  * an optional SECOND parameter called `appliance_columns` gets a list of appliance names
  * return a DataFrame / Series / dict / number / matplotlib figure
After adding a file press "Rescan functions" in the Lab (no restart needed).
"""


def appliance_peak_hour(data, appliance_columns):
    """For each appliance: the hour of day (1-24) at which its average power is highest."""
    return data.groupby("hour")[appliance_columns].mean().idxmax().to_frame("peak_hour")
