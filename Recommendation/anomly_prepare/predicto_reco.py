
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[2]

HISTORICAL_DIR = (
    PROJECT_DIR / "Recommendation" / "anomly_detection" / "predicted_anomly"
)

APPLIANCE_FILE = HISTORICAL_DIR / "predicted_appliance_daily_anomalies.csv"
HOUSEHOLD_FILE = HISTORICAL_DIR / "predicted_total_daily_anomalies.csv"


def load_data(file):

    try:
        return pd.read_csv(file)

    except (FileNotFoundError, pd.errors.EmptyDataError):
        return pd.DataFrame()


def format_message(row, subject):
    if subject=="Appliance":
        subject=row[subject]
    date = pd.to_datetime(row["Date"]).strftime("%d %b %Y")

    return (
        f"On {date}, {subject} consumed "
        f"{row['Actual_kWh']:.2f} kWh, which was "
        f"{row['Percentage_Higher']:.1f}% higher than its "
        f"normal {row['Reference_Type'].lower()} of "
        f"{row['Reference_Average_kWh']:.2f} kWh."
    )
def House_anomly_list():
    return get_historical_messages(HOUSEHOLD_FILE,"the household")

def Appliance_anomly_list():
    return get_historical_messages(APPLIANCE_FILE,"Appliance")


def get_historical_messages(file,ano_type):

    messages = []

    anomly_data=load_data(file,)
    if anomly_data.empty:
        return [f"No anomalies found in {ano_type}."]
    else:    
        for _, row in anomly_data.iterrows():
            messages.append((
            pd.to_datetime(row["Date"]),
            format_message(row, ano_type)
        ))
    '''if household_data.empty:
            print("No anomalies in full household power usage")
    else:
        for _, row in household_data.iterrows():
        
            messages.append((
            pd.to_datetime(row["Date"]),
            format_message(row, "the household")
        ))'''
    messages.sort(key=lambda x: x[0])

    return [message for _, message in messages]


if __name__ == "__main__":

   # results = get_historical_messages()
    Test=int(input("Enter 1 or 2"))
    if Test==1: 
        results=Appliance_anomly_list()
    elif Test==2:
        results=House_anomly_list()
    print("\n========== HISTORICAL ENERGY ALERTS ==========")
    #print(results)
    if results:
        for message in results:
            print("\n" + message)
    else:
        print("\nNo historical anomalies found.")
