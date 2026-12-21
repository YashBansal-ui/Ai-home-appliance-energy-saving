import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "energy_data.db"
def Main():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            r.id,
            r.sensor_id,
            m.appliance_name,
            m.room_name,
            r.timestamp,
            r.energy_kwh
        FROM sensor_readings r
        JOIN sensor_mapping m
        ON r.sensor_id = m.sensor_id
        ORDER BY r.id DESC
    """)

    rows = cursor.fetchall()

    print("\n========== SENSOR READINGS ==========\n")

    for row in rows:
        print(row)

    print("\nTotal readings:", len(rows))

    connection.close()