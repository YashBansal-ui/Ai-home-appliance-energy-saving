from pathlib import Path

from Database import Database_create
from Database import Generate_csv
from Database import View_database


DB_PATH = Path(__file__).resolve().parent / "Database" / "energy_data.db"


def create_database():

    if DB_PATH.exists():
        print("Database already exists.")
    else:
        Database_create.initialize_database()


def view_database():

    View_database.Main()


def create_csv():

    Generate_csv.main()



while True:
    Start = input(
        "\n\nEnter \n 1 to view Database\n 2 to Create Database \n 3 to Create CSV file \n 0 to Exit \n")

    match Start:
        case '1':
            view_database()
        case '2':
            create_database()
        case '3':
            create_csv()
        case '0':
            break
        case _:
            print("Invalid choice")

