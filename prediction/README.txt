HOW TO USE IT?
JUST COPY PASTE WHOLE FOLDER AT MAIN PROGRAM
IT USES RELATIVE PATHING SO THERE IS NO ISSUE OF PATHS OF FILE
USE Prediction.py it has call function for all of our prediction
USE THEM TO JUST GET YOUR NUMBERS 
IT HAS DATE/TIME AND POWER OUTPUTS

FUNCTIONS ARE:
Function name			What it returns

get_daily_household()		Next 7 days of household energy predictions
get_hourly_household()		Next 24 hours of household energy predictions
get_daily_appliances()		Next 3 days of predictions for each appliance
get_hourly_appliances()		Next 72 hours of predictions for each appliance

HERE'S AN EXAMPLE

from prediction import get_daily_household
data = get_daily_household()
print(data)

CONTACT ME FOR MORE DETAILS AND ANY QUERY!!!


CURRENTLY WE HAVE TO MANUALLY RUN MODELS FROM INSIDE TO UPDATE THEIR NEW DATA, SO WE NEED TO ADD A BUTTON FOR IT
I WILL MAKE A MODULE WHICH WILL PERFORM THESE OPERATION BUT CURRENTLY YOU MAY NEED TO CALL EACH MODEL INDIVIDUALLY 

MAIN FILE IS POWER_DATA IN DATASET FOLDER, OTHER TWO ARE JUST FOR TESTING, 
SO IF YOU NEED TO CHANGE DATA REPLCAE THAT FILE OR ADD NEW FILE THERE AND RENAME FILE NAME IN data_prepare module AND RUN ALL MODELS AGAIN.