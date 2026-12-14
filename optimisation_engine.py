
import pandas as pd
import joblib

# Load our trained ML model

model = joblib.load("survival_model.pkl")

# BOOKING CONDITIONS

booking_earnings = 300
booking_duration = 60

traffic = 1
scheduled = 0

cancellation_compensation = 50
risk_tolerance = 20
company_budget = 5

minimum_income = 150
maximum_waiting_time = 25

# TRANSPORTATION OPTIONS
# Costs represent accumulated expenses
# at the start of each five-minute interval.

routes = [
    {
        "name": "Direct Transport",
        "pickup_time": 20,
        "costs": [80, 80, 80, 80]
    },
    {
        "name": "Bus + Auto",
        "pickup_time": 20,
        "costs": [0, 15, 80, 80]
    }
]


# FUNCTION TO EVALUATE EACH ROUTE

def evaluate_route(route):

    pickup_time = route["pickup_time"]
    costs = route["costs"]

    elapsed_times = list(
        range(0, pickup_time, 5)
    )

    # Prepare inputs for ML model

    features = pd.DataFrame({
        "pickup_time": [pickup_time] * len(elapsed_times),
        "traffic": [traffic] * len(elapsed_times),
        "scheduled": [scheduled] * len(elapsed_times),
        "elapsed_time": elapsed_times
    })

    # Predict conditional cancellation probabilities

    risks = model.predict_proba(features)[:, 1]

    survival = 1.0

    expected_income = 0
    expected_company_cost = 0
    expected_driver_loss = 0
    expected_time = 0
    maximum_loss = 0

    # Evaluate each journey interval

    for elapsed, risk, cost in zip(
        elapsed_times, risks, costs
    ):

        # Cancellation probability for this interval

        probability = survival * risk

        # Dynamic additional compensation

        extra = max(
            0,
            cost
            - cancellation_compensation
            - risk_tolerance
        )

        # Driver income if cancelled

        net_income = (
            cancellation_compensation
            + extra
            - cost
        )

        loss = max(0, -net_income)

        # Calculate expected financial outcomes

        expected_income += (
            probability * net_income
        )

        expected_company_cost += (
            probability * extra
        )

        expected_driver_loss += (
            probability * loss
        )

        maximum_loss = max(
            maximum_loss, loss
        )

        # Assume cancellation occurs at
        # the midpoint of the interval

        expected_time += (
            probability * (elapsed + 2.5)
        )

        # Update survival probability

        survival *= (1 - risk)

    # Successful booking outcome

    completed_income = (
        booking_earnings - costs[-1]
    )

    completed_time = (
        pickup_time + booking_duration
    )

    expected_income += (
        survival * completed_income
    )

    expected_time += (
        survival * completed_time
    )

    # Net hourly earnings

    hourly_income = (
        60 * expected_income / expected_time
    )

    # Check all constraints

    eligible = (
        expected_company_cost <= company_budget
        and expected_income >= minimum_income
        and pickup_time <= maximum_waiting_time
        and maximum_loss <= risk_tolerance
    )

    return {
        "name": route["name"],
        "cancellation": 1 - survival,
        "income": expected_income,
        "company_cost": expected_company_cost,
        "driver_loss": expected_driver_loss,
        "hourly_income": hourly_income,
        "eligible": eligible
    }


# EVALUATE ALL AVAILABLE ROUTES

results = []

print("\n===== DRIVERFLOW AI ENGINE =====")

for route in routes:

    result = evaluate_route(route)

    results.append(result)

    print("\nRoute:", result["name"])

    print(
        "Predicted cancellation probability:",
        round(result["cancellation"] * 100, 2), "%"
    )

    print(
        "Expected driver income:",
        round(result["income"], 2)
    )

    print(
        "Expected company expense:",
        round(result["company_cost"], 2)
    )

    print(
        "Expected driver loss:",
        round(result["driver_loss"], 2)
    )

    print(
        "Net hourly earnings:",
        round(result["hourly_income"], 2)
    )

    print("Eligible:", result["eligible"])


# FIND OPTIMAL ROUTE

eligible_routes = [
    result for result in results
    if result["eligible"]
]

print("\n===== AI RECOMMENDATION =====")

if eligible_routes:

    best_route = max(
        eligible_routes,
        key=lambda route: route["hourly_income"]
    )

    print("Best route:", best_route["name"])

    print(
        "Expected driver income:",
        round(best_route["income"], 2)
    )

    print(
        "Expected hourly earnings:",
        round(best_route["hourly_income"], 2)
    )

else:

    print("No feasible route available")
