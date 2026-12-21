
import paho.mqtt.client as mqtt
import json
import time
import random
from datetime import datetime

BROKER = "localhost"
PORT = 1883

SENSORS = ["S001", "S002", "S003"]

clients = []


def start_sensor(sensor_id):

    topic = f"home/sensors/{sensor_id}/reading"

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=f"sensor_{sensor_id}"
    )

    client.connect(BROKER, PORT, 60)
    client.loop_start()

    print(f"{sensor_id} connected")

    clients.append((client, sensor_id, topic))


def main():

    try:

        for sensor_id in SENSORS:
            start_sensor(sensor_id)

        while True:

            for client, sensor_id, topic in clients:

                data = {
                    "sensor_id": sensor_id,
                    "timestamp": datetime.now().replace(microsecond=0).isoformat(),
                    "energy_kwh": round(random.uniform(0.1, 1.0), 3)
                }

                message = json.dumps(data)

                client.publish(topic, message, qos=1)

                print(f"{sensor_id} sent:", message)

            time.sleep(1)

    except KeyboardInterrupt:
        print("\nSensors stopped")

    finally:
        for client, sensor_id, topic in clients:
            client.loop_stop()
            client.disconnect()

        clients.clear()


if __name__ == "__main__":
    main()
