
import math
import pandas as pd

# EXPERIMENT 21 - DRIVER REPOSITIONING

# Load actual predictions from our demand model

forecast = pd.read_csv("demand_predictions.csv")

current_location = "Salt Lake"

prediction_window = 60

# Expected net earnings conditional on receiving a booking
# Obtained from Experiment 15

expected_booking_income = 167.61

# Hypothetical driver availability and relocation conditions

zone_conditions = {
    "Park Street": [24, 35, 25],
    "New Town": [6, 25, 15],
    "Salt Lake": [12, 0, 0],
    "Ballygunge": [4, 60, 35],
    "Alipore": [3, 55, 40]
}

results = []

print("\n===== DRIVERFLOW REPOSITIONING ENGINE =====")

print("Current location:", current_location)

for row in forecast.itertuples(index=False):

    zone = row.zone
    demand = row.predicted_bookings

    drivers, cost, travel_time = zone_conditions[zone]

    # Remaining time to receive a booking

    remaining_time = max(
        0,
        prediction_window - travel_time
    )

    # Expected booking opportunities per driver

    individual_demand = (
        demand / (drivers + 1)
        * remaining_time / 60
    )

    # Probability of receiving at least one booking

    booking_probability = (
        1 - math.exp(-individual_demand)
    )

    # Probability of receiving no booking

    no_booking_probability = (
        1 - booking_probability
    )

    # Expected repositioning value

    repositioning_value = (
        booking_probability * expected_booking_income
        - cost
    )

    results.append({
        "Location": zone,
        "Demand": demand,
        "Other Drivers": drivers,
        "Travel Cost": cost,
        "Travel Time": travel_time,
        "Booking Probability": booking_probability * 100,
        "No Booking Probability": no_booking_probability * 100,
        "Expected Value": repositioning_value
    })


# Compare all possible locations

df = pd.DataFrame(results)

df = df.sort_values(
    "Expected Value",
    ascending=False
)

print("\n===== LOCATION COMPARISON =====\n")

print(df.round(2).to_string(index=False))


# Compare relocation against staying

stay_value = df.loc[
    df["Location"] == current_location,
    "Expected Value"
].iloc[0]

best = df.iloc[0]

additional_value = (
    best["Expected Value"] - stay_value
)

print("\n===== DRIVERFLOW RECOMMENDATION =====")

print("Current location:", current_location)

print("Recommended location:", best["Location"])

print(
    "Booking probability:",
    round(best["Booking Probability"], 2), "%"
)

print(
    "Expected value:",
    round(best["Expected Value"], 2)
)

print(
    "Value of staying:",
    round(stay_value, 2)
)

print(
    "Expected benefit of relocation:",
    round(additional_value, 2)
)

if best["Location"] == current_location:

    print("Decision: Stay in current location")

else:

    print("Decision: Relocate")

df.to_csv(
    "repositioning_results.csv",
    index=False
)

print("\nResults saved successfully!")
