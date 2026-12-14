
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.linear_model import PoissonRegressor
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error

rng = np.random.default_rng(42)

# SIMULATED KOLKATA ZONES
# Values: base demand, morning effect, evening effect

zones = {
    "Park Street": [4, 0.3, 1.5],
    "Ballygunge": [3, 0.8, 1.0],
    "Salt Lake": [4, 1.3, 0.8],
    "New Town": [5, 1.2, 0.9],
    "Alipore": [2, 0.6, 1.0]
}

# GENERATE 56 DAYS OF HOURLY BOOKING DATA

records = []

dates = pd.date_range(
    start="2026-10-01",
    periods=56 * 24,
    freq="h"
)

for timestamp in dates:

    hour = timestamp.hour
    weekend = int(timestamp.dayofweek >= 5)

    morning_peak = np.exp(
        -((hour - 9) / 3) ** 2
    )

    evening_peak = np.exp(
        -((hour - 20) / 3) ** 2
    )

    for zone, parameters in zones.items():

        base, morning, evening = parameters

        expected_demand = base * np.exp(
            morning * morning_peak
            + evening * evening_peak
            + 0.25 * weekend
        )

        actual_bookings = rng.poisson(
            expected_demand
        )

        records.append({
            "timestamp": timestamp,
            "zone": zone,
            "hour": hour,
            "weekend": weekend,
            "bookings": actual_bookings
        })

df = pd.DataFrame(records)

# SAVE SYNTHETIC DEMAND DATA

df.to_csv("kolkata_demand.csv", index=False)

# CREATE MODEL FEATURES

df["zone_hour"] = (
    df["zone"] + "_" + df["hour"].astype(str)
)

features = ["zone_hour", "weekend"]

# CHRONOLOGICAL TRAIN-TEST SPLIT

cutoff = dates[42 * 24]

train = df[df["timestamp"] < cutoff].copy()

test = df[df["timestamp"] >= cutoff].copy()

# TRAIN POISSON REGRESSION MODEL

preprocessor = ColumnTransformer([
    (
        "categorical",
        OneHotEncoder(handle_unknown="ignore"),
        ["zone_hour"]
    ),
    (
        "numeric",
        "passthrough",
        ["weekend"]
    )
])

model = Pipeline([
    ("preprocessor", preprocessor),
    ("regression", PoissonRegressor(
        alpha=0.001,
        max_iter=1000
    ))
])

model.fit(
    train[features],
    train["bookings"]
)

# EVALUATE FORECAST ACCURACY

predictions = model.predict(test[features])

mae = mean_absolute_error(
    test["bookings"],
    predictions
)

# HISTORICAL AVERAGE BASELINE

historical_average = train.groupby(
    ["zone", "hour"]
)["bookings"].mean()

baseline_predictions = [
    historical_average.loc[(zone, hour)]
    for zone, hour in zip(
        test["zone"], test["hour"]
    )
]

baseline_mae = mean_absolute_error(
    test["bookings"],
    baseline_predictions
)

print("\n===== DRIVERFLOW DEMAND FORECAST =====")

print("Total records:", len(df))
print("Training records:", len(train))
print("Testing records:", len(test))

print("Historical baseline MAE:",
      round(baseline_mae, 3))

print("Poisson regression MAE:",
      round(mae, 3))

# PREDICT SATURDAY 9 PM DEMAND

forecast = pd.DataFrame({
    "zone": list(zones.keys()),
    "hour": 21,
    "weekend": 1
})

forecast["zone_hour"] = (
    forecast["zone"]
    + "_"
    + forecast["hour"].astype(str)
)

forecast["predicted_bookings"] = model.predict(
    forecast[features]
)

forecast = forecast.sort_values(
    "predicted_bookings",
    ascending=False
)

print("\n===== SATURDAY 9 PM FORECAST =====")

print(
    forecast[["zone", "predicted_bookings"]]
    .round(2)
    .to_string(index=False)
)

forecast.to_csv(
    "demand_predictions.csv",
    index=False
)

# VISUALISE PREDICTED DEMAND

plt.figure(figsize=(9, 5))

plt.bar(
    forecast["zone"],
    forecast["predicted_bookings"]
)

plt.title("DriverFlow - Predicted Hourly Demand")
plt.xlabel("Kolkata Zone")
plt.ylabel("Expected Bookings")
plt.tight_layout()

plt.show()
