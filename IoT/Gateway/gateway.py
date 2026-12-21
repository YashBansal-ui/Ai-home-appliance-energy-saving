import paho.mqtt.client as mqtt
import sqlite3
import json
from pathlib import Path
from datetime import datetime

BROKER = "localhost"
PORT = 1883
TOPIC = "home/sensors/+/reading"

#from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR.parent / "Database" / "energy_data.db"
def main():
    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            print("Connected to MQTT Broker")
            client.subscribe(TOPIC)
            print("Listening for sensor readings...")
        else:
            print("Connection failed:", reason_code)


    def on_message(client, userdata, message):

        try:
            data = json.loads(message.payload.decode())

            sensor_id = data.get("sensor_id")
            timestamp = data.get("timestamp")
            energy = data.get("energy_kwh")

            if not sensor_id or not timestamp or energy is None:
                print("Invalid sensor data")
                return

            energy = float(energy)

            if energy < 0:
                print("Invalid energy value")
                return

            datetime.fromisoformat(timestamp)

            connection = sqlite3.connect(DB_PATH)
            cursor = connection.cursor()

            cursor.execute("""
                SELECT sensor_id FROM sensor_mapping
                WHERE sensor_id = ?
            """, (sensor_id,))

            if cursor.fetchone() is None:
                print("Unregistered sensor:", sensor_id)
                connection.close()
                return

            cursor.execute("""
                INSERT OR IGNORE INTO sensor_readings
                (sensor_id, timestamp, energy_kwh)
                VALUES (?, ?, ?)
            """, (sensor_id, timestamp, energy))

            connection.commit()
            connection.close()

            print(f"Saved: {sensor_id} | {energy} kWh | {timestamp}")

        except (json.JSONDecodeError, UnicodeDecodeError, ValueError) as error:
            print("Invalid message:", error)

        except sqlite3.Error as error:
            print("Database error:", error)


    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id="energy_gateway"
    )

    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER, PORT, 60)
    client.loop_forever()