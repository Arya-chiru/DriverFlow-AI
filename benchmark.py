
import random
import pandas as pd
import joblib

from functools import lru_cache
from dispatch_solver import optimise_dispatch

# Load trained cancellation prediction model

model = joblib.load("survival_model.pkl")

rng = random.Random(42)

# SIMULATION PARAMETERS

N = 100
BUDGET = 35
F = 50
L = 20
MIN_INCOME = 150
MAX_WAIT = 25


# PREDICT CANCELLATION RISKS

@lru_cache(maxsize=None)
def predict_risks(eta, traffic, scheduled):

    features = pd.DataFrame({
        "pickup_time": eta,
        "traffic": traffic,
        "scheduled": scheduled,
        "elapsed_time": list(range(0, eta, 5))
    })

    return model.predict_proba(features)[:, 1]


# EVALUATE FINANCIAL OUTCOMES

def evaluate(option, dynamic):

    costs = option["costs"]

    survival = 1.0

    income = 0.0
    expense = 0.0
    loss = 0.0

    fixed_extra = max(0, costs[-1] - F - L)

    risks = predict_risks(
        option["eta"],
        option["traffic"],
        option["scheduled"]
    )

    for q, cost in zip(risks, costs):

        probability = survival * q

        if dynamic:
            extra = max(0, cost - F - L)
        else:
            extra = fixed_extra

        net = F + extra - cost

        income += probability * net

        expense += probability * extra

        loss += probability * max(0, -net)

        survival *= 1 - q

    income += survival * (
        option["fare"] - costs[-1]
    )

    return {
        **option,
        "income": income,
        "company_cost": expense,
        "loss": loss,
        "completion": survival,
        "eligible": (
            income >= MIN_INCOME
            and option["eta"] <= MAX_WAIT
            and expense <= 5
        )
    }


# GENERATE SIMULATED BOOKINGS

options = []

for customer in range(N):

    fare = rng.randint(250, 450)
    traffic = rng.randint(0, 2)
    scheduled = rng.randint(0, 1)

    candidate_drivers = rng.sample(
        range(N), 5
    )

    for driver in candidate_drivers:

        eta = rng.choice([10, 15, 20, 25, 30])

        cost = rng.randint(50, 130)

        base = {
            "driver": driver,
            "customer": customer,
            "fare": fare,
            "traffic": traffic,
            "scheduled": scheduled
        }

        # OPTION 1 - DIRECT TRANSPORT

        options.append({
            **base,
            "name": "Direct",
            "eta": eta,
            "costs": [cost] * (eta // 5)
        })

        # OPTION 2 - BUS + AUTO

        split_eta = eta + rng.choice([0, 5, 10])

        split_cost = max(
            10, cost - rng.randint(5, 25)
        )

        stages = split_eta // 5

        costs = (
            [0, min(15, split_cost)]
            + [split_cost] * max(0, stages - 2)
        )

        costs[-1] = split_cost

        options.append({
            **base,
            "name": "Bus + Auto",
            "eta": split_eta,
            "costs": costs
        })


# BUILD ELIGIBLE CANDIDATES

def build_candidates(dynamic):

    results = [
        evaluate(option, dynamic)
        for option in options
    ]

    return [
        result for result in results
        if result["eligible"]
    ]


# BASELINE ALGORITHMS

def greedy(candidates, nearest):

    chosen = []
    used_drivers = set()

    remaining_budget = BUDGET

    for customer in range(N):

        available = [
            c for c in candidates
            if c["customer"] == customer
            and c["driver"] not in used_drivers
            and c["company_cost"] <= remaining_budget
        ]

        if available:

            if nearest:

                best = min(
                    available,
                    key=lambda c: (
                        c["eta"], -c["income"]
                    )
                )

            else:

                best = max(
                    available,
                    key=lambda c: c["income"]
                )

            chosen.append(best)

            used_drivers.add(best["driver"])

            remaining_budget -= best["company_cost"]

    return chosen


# PREPARE BOTH COMPENSATION MODELS

fixed = build_candidates(False)

dynamic = build_candidates(True)


# RUN ALL FOUR ALGORITHMS

algorithms = {

    "Nearest Driver":
        greedy(fixed, True),

    "Greedy Allocation":
        greedy(fixed, False),

    "Fixed Compensation + MILP":
        optimise_dispatch(fixed, BUDGET),

    "DriverFlow AI":
        optimise_dispatch(dynamic, BUDGET)

}


# COMPARE PERFORMANCE

summary = []

for name, assignments in algorithms.items():

    assigned = len(assignments)

    expected_completed = sum(
        c["completion"] for c in assignments
    )

    income = sum(
        c["income"] for c in assignments
    )

    expense = sum(
        c["company_cost"] for c in assignments
    )

    loss = sum(
        c["loss"] for c in assignments
    )

    summary.append({
        "Algorithm": name,
        "Assigned": assigned,
        "Expected Completed": round(expected_completed, 2),
        "Driver Income": round(income, 2),
        "Company Expense": round(expense, 2),
        "Driver Loss": round(loss, 2),
        "Loss per Booking": round(
            loss / assigned, 2
        ) if assigned else 0
    })


# DISPLAY AND SAVE BENCHMARK RESULTS

results = pd.DataFrame(summary)

print("\n===== DRIVERFLOW BENCHMARK =====\n")

print(results.to_string(index=False))

results.to_csv(
    "benchmark_results.csv",
    index=False
)

print("\nBenchmark results saved successfully!")
