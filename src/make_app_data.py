# Makes the small json files that the web app reads.
# Run from the project folder: python src/make_app_data.py

import json
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

daily = pd.read_csv("data/processed/dhaka_daily.csv", parse_dates=["date"])
hourly = pd.read_csv("data/processed/dhaka_hourly.csv", parse_dates=["time"])
weather = pd.read_csv("data/processed/dhaka_weather.csv", parse_dates=["date"])

daily = daily[daily["station"] == "Darussalam"]
hourly = hourly[hourly["station"] == "Darussalam"]


# numbers for the charts
daily["year"] = daily["date"].dt.year
daily["month"] = daily["date"].dt.month
by_month = daily.groupby("month")["PM2.5"].mean().round(1)

# same rule as notebook 2: every month needs at least 10 days
table = daily.pivot_table(index="year", columns="month", values="PM2.5", aggfunc=["mean", "count"])
good = (table["count"] >= 10).all(axis=1)
by_year = table["mean"][good].mean(axis=1).round(1)

by_hour = hourly.groupby([hourly["time"].dt.month, hourly["time"].dt.hour])["PM2.5"].mean().round(1)

charts = {
    "months": by_month.tolist(),
    "years": by_year.index.tolist(),
    "year_values": by_year.tolist(),
    "hours": {month: by_hour[month].tolist() for month in range(1, 13)},
}


# same columns as notebook 3
data = daily[["date", "PM2.5"]].merge(weather, on="date")
data["tomorrow"] = data["PM2.5"].shift(-1)
data["yesterday"] = data["PM2.5"].shift(1)
data["two_days_ago"] = data["PM2.5"].shift(2)
data["last_7_days"] = data["PM2.5"].rolling(7, min_periods=4).mean()

day_number = data["date"].dt.day_of_year
data["year_sin"] = np.sin(2 * np.pi * day_number / 365)
data["year_cos"] = np.cos(2 * np.pi * day_number / 365)

inputs = ["PM2.5", "yesterday", "two_days_ago", "last_7_days",
          "temperature", "humidity", "wind_speed", "wind_east", "wind_north",
          "year_sin", "year_cos"]

data = data.dropna(subset=inputs + ["tomorrow"])
year = (data["date"] + pd.Timedelta(days=1)).dt.year

train = data[year <= 2022]
test = data[year == 2024]

model = LinearRegression()
model.fit(train[inputs], train["tomorrow"])

# a linear model is only one number per input plus a start value
saved_model = {
    "start": model.intercept_,
    "weights": dict(zip(inputs, model.coef_)),
}

days = {}
for _, row in test.iterrows():
    date = row["date"].strftime("%Y-%m-%d")
    days[date] = row[inputs + ["tomorrow"]].astype(float).round(4).to_dict()


json.dump(charts, open("app/data/charts.json", "w"))
json.dump(saved_model, open("app/data/model.json", "w"), indent=2)
json.dump(days, open("app/data/days.json", "w"))
print("saved", len(days), "days")
