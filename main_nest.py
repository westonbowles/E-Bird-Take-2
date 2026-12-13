# import libraries
import requests
import json
import seaborn as sns
import os
import datetime
import pandas as pd
import csv
import matplotlib.pyplot as plt
import contextily as ctx

## UPLOAD DATA INTO JSON ##
birdkey = os.environ.get("BIRDKEY")

def upload_data():
    url = "https://api.ebird.org/v2/data/obs/US-UT-005/recent?key=" + str(birdkey) # you will NOT steal my key to bird api
    request = requests.get(url)
    bird_json = json.loads(request.text)

## IMPORT DATA INTO CSV FILE ##
    lines = []

    fields = ["comName", "locName", "howMany", "lat", "lng", "obsDt"]

    with open("/workspaces/E-Bird-Take-2/eagle_eye.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(bird_json[::-1])

## APPEND ANY NEW DATA ##
def append_data():
   file = open("/workspaces/E-Bird-Take-2/eagle_eye.csv")
   lines = file.readlines()
   most_recent = lines[-1].split(",")[-1].strip()
   file.close()

   # get today's date
   today = datetime.datetime.now()
   today = today.strftime("%Y-%m-%d")

   # API call
   url = "https://api.ebird.org/v2/data/obs/US-UT-005/recent?key=" + str(birdkey)

   request = requests.get(url)
   stock_json = json.loads(request.text)
   date_key = "obsDt"

   new_data = []

   for dict in stock_json:
       if dict[date_key] == most_recent:
           break
       new_data.append(dict["comName"] + ", " + dict["locName"] + ", " + dict["howMany"] + ", " + str(dict["lat"]) + ", " + str(dict["lng"]) + ", " + dict["obsDt"] + "\n")


   new_data = new_data[::-1]
   file = open("/workspaces/E-Bird-Take-2/eagle_eye.csv", "a")
   file.writelines(new_data)


## INITIALIZE PANDAS ##
upload_data()
df = pd.read_csv("/workspaces/E-Bird-Take-2/eagle_eye.csv")
df.info()

## VIZUALIZATION 1 - BAR CHART # of sightings ##
# create a dictionary to store results
results = {}

totals = (df.groupby("comName")["howMany"].sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index())

sns.barplot(data=totals, x="howMany", y="comName")
plt.title("Specimens Sighted per Species")
plt.xlabel("Birds Counted")
plt.ylabel("")

plt.savefig("top_species.png", dpi=150, bbox_inches="tight")
plt.close()

# add to results
results["Most Sighted"] = totals.iloc[0]["comName"]

## VIZUALIZATION 2 - LINE CHART # of sightings over time ##
df["obsDt"] = pd.to_datetime(df["obsDt"])
daily = df.groupby(df["obsDt"].dt.date)["howMany"].sum()

plt.figure(figsize=(10, 5))
plt.plot(daily.index, daily.values, marker="o")
plt.title("Total Birds Counted per Day")
plt.xlabel("")
plt.ylabel("Birds Counted")

plt.savefig("birds_per_day.png", dpi=150, bbox_inches="tight")
plt.show()

# add to results
results["Day w/ the Most Sightings"] = f"{daily.idxmax()}: {daily.max()}"

## VIZUALIZATION 3 - HEATMAP # of sightings x location ## 

# make sure there are no missing values
df = df.dropna(subset=["lat", "lng"])

fig, ax = plt.subplots(figsize=(10,10))

# add heat layer (longitude x, latitude y)
heat = ax.hexbin(df["lng"], df["lat"], gridsize=25, cmap="hot_r", mincnt=1, alpha=0.7)

# adding a map background
carto_key = os.environ.get("CARTOKEY")
url = "https://basemaps.cartocdn.com/light_all/{z}/{x}/{y}.png?key=" + str(carto_key)

ctx.add_basemap(ax, crs="EPSG:4326", source=url, attribution="© OpenStreetMap contributors © CARTO")

fig.colorbar(heat, ax=ax, label="Number of Recordss", shrink=0.7)
ax.set_title("Recent Bird Sightings")
ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")

fig.savefig("bird_heatmap.png", dpi=200, bbox_inches="tight")

# add to results
counts = heat.get_array()
top = counts.argmax()
lng, lat = heat.get_offsets()[top]

results["Busiest Location"] = f"The Busiest Location Is at {lat} latitude, {lng} longitude"

## SAVE KEY FINDINGS DICTIONARY INTO A JSON FILE ##
with open("/workspaces/E-Bird-Take-2/results.json", "w") as file:
    json.dump(results, file, indent=4)