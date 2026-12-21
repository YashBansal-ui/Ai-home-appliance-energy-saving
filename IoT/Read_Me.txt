Just copy and paste this folder.
Currently it just create a separate file and don't edit main database(as we will need to change some things like sensor ID_mapping and their power usage)
put it in exact directory as prediction (it will create file in DATASET folder inside it)

Don't integrate it in system its just a standalone part which is used to tell a possible way to collect data and doesn't affect our main program in any way.
If were to integrate it then I won't affect anything just change our main csv file which we are using for data input but creating such file will take a lot of timr as currently it creates record for each appliance for each second. Therefore it will take a real day to get data for 24hr unless artificially its speed is increased.

Currently it contains full mosquito folder (not installation module)(I don't know if just copying it will make it work or if we need to manually install it in system)
We are currently using MQTT technique only.

SO how to use it?
follow these step:

1) Run main():

2) Run create database

3) Close it

4) Run IoT_control

5) Run the mosquito broker, gateway and simulation option(4) (chances are system may block it for security reasons)

6) Let it run for at least 30 minutes (it creates 1 entry for 3 devices every second so 30 minutes is needed to get enough data for 1 entry)
 NOTE: you can close it earlier but then csv file will be empty as it takes exact 30miunte aggregate as input

7)re run main()

8) run view database and create_csv as required
NOTE: create_csv will also delete the entries from database that were added so that it win't infinitely increase in size from each reading entered

required libraries:
 sqlite3, json, time, random, datetime, pathlib, threading, subprocess, sys, csv, paho-mqtt
