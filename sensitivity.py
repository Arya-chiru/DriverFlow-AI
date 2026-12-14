
import random
import pandas as pd

from benchmark import predict_risks
from dispatch_solver import optimise_dispatch

F = 50
L = 20

CUSTOMERS = 40
REPETITIONS = 5

# Scenario, drivers, budget,
# cancellation hazard multiplier, cost multiplier

scenarios = [
    ["Normal", 40, 14, 1.0, 1.0],
    ["Driver Shortage", 25, 14, 1.0, 1.0],
    ["Driver Oversupply", 60, 14, 1.0, 1.0],
    ["Low Budget", 40, 7, 1.0, 1.0],
    ["High Budget", 40, 28, 1.0, 1.0],
    ["High Cancellation", 40, 14, 1.5, 1.0],
    ["High Transport Cost", 40, 14, 1.0, 1.25]
]


# GENERATE SIMULATED OPTIONS

def generate_options(drivers, seed, cost_multiplier):

    rng = random.Random(seed)

    options = []

    for customer in range(CUSTOMERS):

        fare = rng.randint(250, 450)
        traffic = rng.randint(0, 2)
        scheduled = rng.randint(0, 1)

        available = rng.sample(
            range(drivers), min(5, drivers)
        )

        for driver in available:

            eta = rng.choice([10, 15, 20, 25, 30])

            cost = rng.randint(50, 130)
            split_discount = rng.randint(5, 25)

            base = {
                "driver": driver,
                "customer": customer,
                "fare": fare,
                "traffic": traffic,
                "scheduled": scheduled
            }

            # Direct transportation

            direct_cost = round(
                cost * cost_multiplier, 2
            )

            options.append({
                **base,
                "name": "Direct",
                "eta": eta,
                "costs": [direct_cost] * (eta // 5)
            })

            # Multi-stage transportation

            split_eta = eta + rng.choice([0, 5, 10])

            split_cost = round(
                max(10, cost - split_discount)
                * cost_multiplier, 2
            )

            stages = split_eta // 5

            costs = (
                [0, min(15 * cost_multiplier, split_cost)]
                + [split_cost] * max(0, stages - 2)
            )

            costs[-1] = split_cost

            options.append({
                **base,
                "name": "Bus + Auto",
                "eta": split_eta,
                "costs": costs
            })

    return options


# EVALUATE FINANCIAL OUTCOMES

def evaluate(option, dynamic, risk_multiplier):

    costs = option["costs"]

    survival = 1.0

    income = 0
    expense = 0
    loss = 0

    fixed_extra = max(
        0, costs[-1] - F - L
    )

    risks = predict_risks(
        option["eta"],
        option["traffic"],
        option["scheduled"]
    )

    for q, cost in zip(risks, costs):

        # Adjust cancellation hazard for stress testing

        q = 1 - (1 - q) ** risk_multiplier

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
            income >= 150
            and expense <= 5
            and option["eta"] <= 25
        )
    }


# RUN REPEATED EXPERIMENTS

results = []

for scenario in scenarios:

    name, drivers, budget, risk, cost = scenario

    print("\nRunning scenario:", name)

    for seed in range(REPETITIONS):

        options = generate_options(
            drivers, seed, cost
        )

        for algorithm, dynamic in [
            ("Fixed MILP", False),
            ("DriverFlow", True)
        ]:

            candidates = [
                evaluate(option, dynamic, risk)
                for option in options
            ]

            candidates = [
                c for c in candidates
                if c["eligible"]
            ]

            assignments = optimise_dispatch(
                candidates, budget
            )

            assigned = len(assignments)

            income = sum(
                a["income"] for a in assignments
            )

            expense = sum(
                a["company_cost"] for a in assignments
            )

            loss = sum(
                a["loss"] for a in assignments
            )

            completed = sum(
                a["completion"] for a in assignments
            )

            results.append({
                "Scenario": name,
                "Seed": seed,
                "Algorithm": algorithm,
                "Assigned": assigned,
                "Expected Completed": completed,
                "Driver Income": income,
                "Company Expense": expense,
                "Driver Loss": loss,
                "Loss per Booking": (
                    loss / assigned
                    if assigned else float("nan")
                )
            })

        print("Completed repetition:", seed + 1)


# SAVE ALL EXPERIMENTAL RESULTS

df = pd.DataFrame(results)

df.to_csv(
    "sensitivity_results.csv",
    index=False
)


# CALCULATE AVERAGE PERFORMANCE

summary = df.groupby(
    ["Scenario", "Algorithm"],
    sort=False
).mean(numeric_only=True)

summary = summary.drop(columns=["Seed"])

print("\n===== SENSITIVITY ANALYSIS =====\n")

print(summary.round(2).to_string())

summary.to_csv("sensitivity_summary.csv")


# CALCULATE PAIRED INCOME IMPROVEMENTS

fixed = df[
    df["Algorithm"] == "Fixed MILP"
].set_index(["Scenario", "Seed"])

dynamic = df[
    df["Algorithm"] == "DriverFlow"
].set_index(["Scenario", "Seed"])

improvement = (
    (dynamic["Driver Income"] - fixed["Driver Income"])
    / fixed["Driver Income"].replace(0, float("nan"))
) * 100

print("\n===== INCOME IMPROVEMENT (%) =====")

print(
    improvement.groupby("Scenario")
    .agg(["mean", "std", "min", "max"])
    .round(2)
)

print("\nSensitivity analysis completed!")
