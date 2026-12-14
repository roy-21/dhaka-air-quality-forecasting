import json
import os
import random
from datetime import date, timedelta

from flask import Flask, render_template, request

app = Flask(__name__, static_folder="public", static_url_path="")

folder = os.path.join(os.path.dirname(__file__), "data")
charts = json.load(open(os.path.join(folder, "charts.json")))
model = json.load(open(os.path.join(folder, "model.json")))
days = json.load(open(os.path.join(folder, "days.json")))

months = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def predict(day):
    total = model["start"]
    for name in model["weights"]:
        total += model["weights"][name] * day[name]
    return total


@app.route("/")
def home():
    month = request.args.get("month", "1")
    if month not in charts["hours"]:
        month = "1"

    return render_template("home.html", charts=charts, months=months,
                           month=int(month), hours=charts["hours"][month])


@app.route("/predict")
def predict_page():
    chosen = request.args.get("date", "2024-01-10")
    first, last = min(days), max(days)
    random_day = random.choice(list(days))

    if chosen not in days:
        return render_template("predict.html", chosen=chosen, first=first, last=last,
                               random_day=random_day, day=None)

    day = days[chosen]
    tomorrow = date.fromisoformat(chosen) + timedelta(days=1)
    predicted = predict(day)

    return render_template("predict.html", chosen=chosen, first=first, last=last,
                           random_day=random_day, day=day, tomorrow=tomorrow, predicted=predicted,
                           error=abs(predicted - day["tomorrow"]))


@app.route("/models")
def models():
    return render_template("models.html")


if __name__ == "__main__":
    app.run(debug=True)
