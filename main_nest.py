# import libraries
import requests
import json
import seaborn as sns
import os

## UPLOAD DATA INTO JSON ##
birdkey = os.environ.get("BIRDKEY")
url = "https://api.ebird.org/v2/data/obs/US-UT-005/recent?key=" + str(birdkey) # you will NOT steal my key to bird api
request = requests.get(url)
bird_json = json.loads(request.text)

## IMPORT DATA INTO CSV FILE ##
lines = []

with open("/workspaces/E-Bird-Take-2/eagle_eye.csv", "w") as file:
  
   # there's always a loop - for loop
   for dict in bird_json:


       # interact with key value pairs
       # print(dict[date_key], dict[close_key])
       # string concatenation
       lines.append(dict["comName"] + ", " + dict["locName"] + ", " + str(dict["lat"]) + ", " + str(dict["lng"]) + ", " + dict["obsDt"] + "\n")


   # reverse the order of our data
   lines = lines[::-1]
  
   # write to a file
   file.writelines(lines)
