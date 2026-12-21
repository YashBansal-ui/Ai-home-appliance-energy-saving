
import sqlite3
import csv
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "energy_data.db"

DATASET_DIR = BASE_DIR.parent.parent / "Pridiction" / "DATASET"

TEMPLATE_CSV = DATASET_DIR / "power_data.csv"
OUTPUT_CSV = DATASET_DIR / "power_data_generated.csv"

READINGS_PER_INTERVAL = 1800

APPLIANCE_MAP = {
    "Living Room Fan": "Fan 2",
    "Bedroom Light": "Light 1",
    "Refrigerator": "Fridge"
}


def create_aggregate_table(cursor):

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS aggregate_readings (
            sensor_id TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            total_energy_kwh REAL NOT NULL,
            PRIMARY KEY (sensor_id, date, time)
        )
    """)

    cursor.execute("DELETE FROM aggregate_readings")


def aggregate_readings(cursor):

    cursor.execute("""
        SELECT sensor_id, timestamp, energy_kwh
        FROM sensor_readings
        ORDER BY sensor_id, timestamp, id
    """)

    readings = cursor.fetchall()

    sensors = {}

    for sensor_id, timestamp, energy in readings:
        sensors.setdefault(sensor_id, []).append((timestamp, energy))

    total_intervals = 0

    for sensor_id, sensor_data in sensors.items():

        for start in range(0, len(sensor_data), READINGS_PER_INTERVAL):

            interval = sensor_data[start:start + READINGS_PER_INTERVAL]

            if len(interval) < READINGS_PER_INTERVAL:
                print(f"{sensor_id}: Ignoring incomplete interval")
                continue

            start_time = datetime.fromisoformat(interval[0][0])

            interval_start = start_time.replace(
                minute=(start_time.minute // 30) * 30,
                second=0,
                microsecond=0
            )

            date = interval_start.strftime("%Y-%m-%d")
            time = interval_start.strftime("%H:%M")

            total_energy = sum(energy for timestamp, energy in interval)

            cursor.execute("""
                INSERT INTO aggregate_readings
                VALUES (?, ?, ?, ?)
            """, (sensor_id, date, time, total_energy))

            total_intervals += 1

    print("Aggregate intervals created:", total_intervals)


def generate_csv(cursor):

    with open(TEMPLATE_CSV, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.reader(file)
        columns = next(reader)

    metadata_columns = [
        "Reading_ID",
        "Month",
        "day",
        "hour",
        "minute",
        "Date"
    ]

    appliance_columns = [
        column for column in columns
        if column not in metadata_columns
    ]

    cursor.execute("""
        SELECT sensor_id, appliance_name
        FROM sensor_mapping
    """)

    mappings = {}

    for sensor_id, appliance_name in cursor.fetchall():

        appliance_column = APPLIANCE_MAP.get(
            appliance_name,
            appliance_name
        )

        if appliance_column not in appliance_columns:
            raise ValueError(
                f"Appliance mapping error: {sensor_id} -> "
                f"{appliance_column} is not a CSV column"
            )

        mappings[sensor_id] = appliance_column

    cursor.execute("""
        SELECT sensor_id, date, time, total_energy_kwh
        FROM aggregate_readings
        ORDER BY date, time, sensor_id
    """)

    aggregate_data = cursor.fetchall()

    intervals = {}

    for sensor_id, date, time, energy in aggregate_data:

        key = (date, time)

        if key not in intervals:
            intervals[key] = {
                column: 0 for column in appliance_columns
            }

        if sensor_id not in mappings:
            print("Unmapped sensor:", sensor_id)
            continue

        appliance = mappings[sensor_id]

        intervals[key][appliance] += energy

    output_rows = []

    for reading_id, (date, time) in enumerate(
        sorted(intervals), start=1
    ):

        date_time = datetime.strptime(
            date + " " + time,
            "%Y-%m-%d %H:%M"
        )

        row = {
            "Reading_ID": reading_id,
            "Month": date_time.month,
            "day": date_time.isoweekday(),
            "hour": date_time.hour if date_time.hour != 0 else 24,
            "minute": 0 if date_time.minute == 0 else 1,
            "Date": date_time.day
        }

        row.update(intervals[(date, time)])

        output_rows.append(row)

    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=columns
        )

        writer.writeheader()
        writer.writerows(output_rows)

    print("CSV generated successfully")
    print("Total CSV rows:", len(output_rows))
    print("Output location:", OUTPUT_CSV)


def main():

    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    if not TEMPLATE_CSV.exists():
        raise FileNotFoundError(
            f"Template CSV not found: {TEMPLATE_CSV}"
        )

    connection = sqlite3.connect(DB_PATH)

    try:

        cursor = connection.cursor()

        create_aggregate_table(cursor)

        aggregate_readings(cursor)

        generate_csv(cursor)

        connection.commit()

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


if __name__ == "__main__":
    main()
