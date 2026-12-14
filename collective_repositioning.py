
import math
import pandas as pd

# EXPERIMENT 22 - COLLECTIVE DRIVER REPOSITIONING

forecast = pd.read_csv("demand_predictions.csv")

TOTAL_DRIVERS = 20
EXPECTED_INCOME = 167.61
PREDICTION_WINDOW = 60

CURRENT_LOCATION = "Salt Lake"

# Background drivers exclude the 20 drivers
# whose locations we are optimising.

zone_conditions = {
    "Park Street": [24, 35, 25],
    "New Town": [6, 25, 15],
    "Salt Lake": [12, 0, 0],
    "Ballygunge": [4, 60, 35],
    "Alipore": [3, 55, 40]
}

zones = []

for row in forecast.itertuples(index=False):

    drivers, cost, travel_time = (
        zone_conditions[row.zone]
    )

    zones.append({
        "name": row.zone,
        "demand": row.predicted_bookings,
        "existing_drivers": drivers,
        "cost": cost,
        "time": travel_time
    })


# CALCULATE INDIVIDUAL BOOKING PROBABILITY

def booking_probability(zone, n):

    if n == 0:
        return 0

    remaining_time = max(
        0,
        PREDICTION_WINDOW - zone["time"]
    )

    individual_demand = (
        zone["demand"]
        / (zone["existing_drivers"] + n)
        * remaining_time / 60
    )

    return 1 - math.exp(-individual_demand)


# CALCULATE TOTAL EXPECTED ZONE VALUE

def zone_value(zone, n):

    if n == 0:
        return 0

    probability = booking_probability(zone, n)

    individual_value = (
        probability * EXPECTED_INCOME
        - zone["cost"]
    )

    return n * individual_value


# DYNAMIC PROGRAMMING OPTIMISATION

dp = {
    0: (0, [])
}

for zone in zones:

    new_dp = {}

    for total in range(TOTAL_DRIVERS + 1):

        best_value = float("-inf")
        best_allocation = None

        for n in range(total + 1):

            previous_drivers = total - n

            if previous_drivers not in dp:
                continue

            previous_value, allocation = (
                dp[previous_drivers]
            )

            total_value = (
                previous_value
                + zone_value(zone, n)
            )

            if total_value > best_value:

                best_value = total_value

                best_allocation = (
                    allocation + [n]
                )

        if best_allocation is not None:

            new_dp[total] = (
                best_value,
                best_allocation
            )

    dp = new_dp


# EXTRACT OPTIMAL ALLOCATION

optimal_value, optimal_allocation = (
    dp[TOTAL_DRIVERS]
)


# BASELINE 1 - ALL DRIVERS STAY

current_zone = next(
    zone for zone in zones
    if zone["name"] == CURRENT_LOCATION
)

stay_value = zone_value(
    current_zone,
    TOTAL_DRIVERS
)


# BASELINE 2 - INDEPENDENT RECOMMENDATION

# Every driver receives the same recommendation
# without accounting for other relocating drivers.

independent_zone = max(
    zones,
    key=lambda zone: zone_value(zone, 1)
)

independent_value = zone_value(
    independent_zone,
    TOTAL_DRIVERS
)


# DISPLAY OPTIMAL ALLOCATION

results = []

for zone, n in zip(zones, optimal_allocation):

    probability = booking_probability(zone, n)

    value = zone_value(zone, n)

    results.append({
        "Location": zone["name"],
        "Existing Drivers": zone["existing_drivers"],
        "Assigned Drivers": n,
        "Booking Probability": (
            probability * 100 if n else None
        ),
        "Total Relocation Cost": n * zone["cost"],
        "Expected Zone Value": value
    })

df = pd.DataFrame(results)

print("\n===== COLLECTIVE REPOSITIONING =====\n")

print(df.round(2).to_string(index=False))

print("\n===== ALGORITHM COMPARISON =====")

print(
    "All drivers stay:",
    round(stay_value, 2)
)

print(
    "Independent recommendation:",
    independent_zone["name"]
)

print(
    "Independent total value:",
    round(independent_value, 2)
)

print(
    "DriverFlow optimal value:",
    round(optimal_value, 2)
)

print(
    "Improvement over staying:",
    round(optimal_value - stay_value, 2)
)

print(
    "Improvement over independent allocation:",
    round(optimal_value - independent_value, 2)
)

df.to_csv(
    "collective_repositioning_results.csv",
    index=False
)

print("\nResults saved successfully!")
