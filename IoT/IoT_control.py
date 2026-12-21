
import subprocess
import threading
import time
from pathlib import Path

from Gateway.gateway import main as gateway_main
from Gateway.Simulation import main as simulation_main

BASE_DIR = Path(__file__).resolve().parent


MOSQUITTO = BASE_DIR / "Mosquitto" / "mosquitto.exe"

mosquitto_process = None
gateway_thread = None
simulation_thread = None


def start_mosquitto():
    global mosquitto_process

    if mosquitto_process and mosquitto_process.poll() is None:
        print("Mosquitto is already running.")
        return

    mosquitto_process = subprocess.Popen(
        [str(MOSQUITTO), "-v"],
        cwd=MOSQUITTO.parent
    )

    print("Mosquitto started.")


def start_gateway():
    global gateway_thread

    if gateway_thread and gateway_thread.is_alive():
        print("Gateway is already running.")
        return

    gateway_thread = threading.Thread(
        target=gateway_main,
        daemon=True
    )

    gateway_thread.start()
    print("Gateway started.")


def start_simulation():
    global simulation_thread

    if simulation_thread and simulation_thread.is_alive():
        print("Simulation is already running.")
        return

    simulation_thread = threading.Thread(
        target=simulation_main,
        daemon=True
    )

    simulation_thread.start()
    print("Simulation started.")


def start_all():
    start_mosquitto()
    time.sleep(1)

    start_gateway()
    time.sleep(1)

    start_simulation()


def stop_mosquitto():
    global mosquitto_process

    if mosquitto_process and mosquitto_process.poll() is None:
        mosquitto_process.terminate()
        mosquitto_process.wait()
        print("Mosquitto stopped.")
    else:
        print("Mosquitto is not running.")


def main():

    while True:

        print("""
========== IoT CONTROL ==========

1. Start Mosquitto
2. Start Gateway
3. Start Simulation
4. Start All

5. Stop Mosquitto
6. Exit
""")

        choice = input("Enter choice: ")

        match choice:

            case "1":
                start_mosquitto()

            case "2":
                start_gateway()

            case "3":
                start_simulation()

            case "4":
                start_all()

            case "5":
                stop_mosquitto()

            case "6":
                stop_mosquitto()
                break

            case _:
                print("Invalid choice.")


if __name__ == "__main__":
    main()
