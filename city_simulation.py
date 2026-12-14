
import numpy as np
import pandas as pd

from optimisation_engine import (
    model,
    evaluate_route,
    routes,
    booking_earnings,
    cancellation_compensation,
    risk_tolerance,
    traffic,
    scheduled
)

# SIMULATION PARAMETERS

TRIALS = 1000
TOTAL_DRIVERS = 20

# Background drivers, relocation cost, travel time

conditions = {
    "Park Street": [24, 35, 25],
    "New Town": [6, 25, 15],
    "Salt Lake": [12, 0, 0],
    "Ballygunge": [4, 60, 35],
    "Alipore": [3, 55, 40]
}

# LOAD OUR PREVIOUS RESULTS

forecast = pd.read_csv("demand_predictions.csv")

collective = pd.read_csv(
    "collective_repositioning_results.csv"
)

fair = pd.read_csv(
    "fair_repositioning_results.csv"
)

independent = pd.read_csv(
    "repositioning_results.csv"
)

# PREPARE FOUR REPOSITIONING STRATEGIES

all_stay = {
    "Salt Lake": TOTAL_DRIVERS
}

best_individual_zone = independent.loc[
    independent["Expected Value"].idxmax(),
    "Location"
]

all_relocate = {
    best_individual_zone: TOTAL_DRIVERS
}

collective_allocation = dict(zip(
    collective["Location"],
    collective["Assigned Drivers"]
))

fair_allocation = dict(zip(
    fair["Location"],
    fair["Assigned Drivers"]
))

strategies = {
    "All Stay": all_stay,
    "Independent": all_relocate,
    "Collective": collective_allocation,
    "Fair DriverFlow": fair_allocation
}


# SELECT BEST PICKUP ROUTE USING AI ENGINE

eligible_routes = []

for route in routes:

    result = evaluate_route(route)

    if result["eligible"]:

        eligible_routes.append(
            (route, result)
        )

if not eligible_routes:

    raise RuntimeError("No eligible pickup route")

best_route, route_result = max(
    eligible_routes,
    key=lambda pair: pair[1]["hourly_income"]
)

pickup_time = best_route["pickup_time"]

costs = best_route["costs"]

elapsed = list(range(0, pickup_time, 5))

features = pd.DataFrame({
    "pickup_time": [pickup_time] * len(elapsed),
    "traffic": [traffic] * len(elapsed),
    "scheduled": [scheduled] * len(elapsed),
    "elapsed_time": elapsed
})

risks = model.predict_proba(features)[:, 1]

# Calculate cumulative cancellation probabilities

survival = 1.0
stage_probabilities = []

for risk in risks:

    stage_probabilities.append(
        survival * risk
    )

    survival *= 1 - risk

cumulative = np.cumsum(stage_probabilities)


# GENERATE RANDOM BOOKING ARRIVALS

def generate_events(seed):

    rng = np.random.default_rng(seed)

    events = {}

    for row in forecast.itertuples(index=False):

        count = rng.poisson(
            row.predicted_bookings
        )

        arrival_times = rng.uniform(
            0, 60, count
        )

        driver_draws = rng.random(count)

        cancellation_draws = rng.random(count)

        events[row.zone] = sorted(zip(
            arrival_times,
            driver_draws,
            cancellation_draws
        ))

    return events


# SIMULATE ONE REPOSITIONING STRATEGY

def simulate(allocation, events):

    total_income = 0
    assigned = 0
    completed = 0
    cancelled = 0

    company_expense = 0
    relocation_expense = 0
    cancellation_loss = 0
    negative_drivers = 0

    for zone, bookings in events.items():

        n = int(allocation.get(zone, 0))

        if n == 0:
            continue

        background, travel_cost, travel_time = (
            conditions[zone]
        )

        # Every driver initially pays relocation cost

        earnings = [-travel_cost] * n

        relocation_expense += n * travel_cost

        available = list(range(n))

        for arrival, driver_draw, cancel_draw in bookings:

            # Drivers cannot receive bookings
            # before reaching their recommended zone

            if arrival < travel_time:
                continue

            if not available:
                break

            # Competition with background drivers

            total_available = (
                background + len(available)
            )

            selected = int(
                driver_draw * total_available
            )

            if selected < background:
                continue

            # Assign one participating driver

            index = selected - background

            driver = available.pop(index)

            assigned += 1

            # Determine cancellation stage

            stage = np.searchsorted(
                cumulative,
                cancel_draw,
                side="right"
            )

            if stage < len(costs):

                cancelled += 1

                cost = costs[stage]

                extra = max(
                    0,
                    cost
                    - cancellation_compensation
                    - risk_tolerance
                )

                income = (
                    cancellation_compensation
                    + extra
                    - cost
                )

                company_expense += extra

                cancellation_loss += max(
                    0, -income
                )

            else:

                completed += 1

                income = (
                    booking_earnings - costs[-1]
                )

            earnings[driver] += income

        total_income += sum(earnings)

        negative_drivers += sum(
            income < 0 for income in earnings
        )

    return {
        "Assigned": assigned,
        "Completed": completed,
        "Cancelled": cancelled,
        "Net Driver Income": total_income,
        "Relocation Expense": relocation_expense,
        "Company Expense": company_expense,
        "Cancellation Loss": cancellation_loss,
        "Drivers With Loss": negative_drivers
    }


# RUN 1000 PAIRED SIMULATIONS

results = []

for seed in range(TRIALS):

    events = generate_events(seed)

    for name, allocation in strategies.items():

        result = simulate(
            allocation,
            events
        )

        results.append({
            "Trial": seed,
            "Strategy": name,
            **result
        })


# ANALYSE RESULTS

df = pd.DataFrame(results)

summary = df.groupby(
    "Strategy",
    sort=False
).mean(numeric_only=True)

summary = summary.drop(columns=["Trial"])

print("\n===== DRIVERFLOW CITY SIMULATION =====")

print("Simulation windows:", TRIALS)

print("Selected pickup route:", best_route["name"])

print("\n===== AVERAGE PERFORMANCE =====\n")

print(summary.round(2).to_string())

# COMPARE FAIR DRIVERFLOW AGAINST BASELINE

stay = summary.loc["All Stay", "Net Driver Income"]

proposed = summary.loc[
    "Fair DriverFlow",
    "Net Driver Income"
]

print("\n===== PERFORMANCE IMPROVEMENT =====")

print(
    "Average income improvement:",
    round(proposed - stay, 2)
)

if stay > 0:

    print(
        "Percentage improvement:",
        round((proposed - stay) / stay * 100, 2),
        "%"
    )

# SAVE RESULTS

df.to_csv(
    "city_simulation_results.csv",
    index=False
)

summary.to_csv(
    "city_simulation_summary.csv"
)

print("\nSimulation completed successfully!")
