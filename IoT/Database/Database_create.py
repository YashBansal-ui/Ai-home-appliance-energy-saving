import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
print(BASE_DIR)
DB_PATH = BASE_DIR / "energy_data.db"
#print("DATABASE USED:", DB_PATH.resolve())

def initialize_database():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_mapping (
            sensor_id TEXT PRIMARY KEY,
            appliance_name TEXT NOT NULL,
            room_name TEXT,
            category TEXT,
            measurement_scope TEXT DEFAULT 'appliance'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sensor_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            energy_kwh REAL NOT NULL,
            UNIQUE(sensor_id, timestamp),
            FOREIGN KEY(sensor_id) REFERENCES sensor_mapping(sensor_id)
        )
    """)

    sensors = [
        ("S001", "Living Room Fan", "Living Room", "Fan", "appliance"),
        ("S002", "Bedroom Light", "Bedroom", "Light", "appliance"),
        ("S003", "Refrigerator", "Kitchen", "Others", "appliance")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO sensor_mapping
        VALUES (?, ?, ?, ?, ?)
    """, sensors)

    connection.commit()
    connection.close()

    print("Database initialized successfully")
    print("Database location:", DB_PATH)


if __name__ == "__main__":
    initialize_database()