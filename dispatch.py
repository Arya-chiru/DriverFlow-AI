
from itertools import product
from optimisation_engine import evaluate_route

# EXPERIMENT 16 - MULTI-DRIVER ALLOCATION

total_company_budget = 5

# Available driver-customer combinations

options = [
    {
        "driver": "Driver 1",
        "customer": "Customer A",
        "name": "Bus + Auto",
        "pickup_time": 15,
        "costs": [0, 15, 35]
    },
    {
        "driver": "Driver 1",
        "customer": "Customer B",
        "name": "Bus + Auto",
        "pickup_time": 20,
        "costs": [0, 15, 80, 80]
    },
    {
        "driver": "Driver 2",
        "customer": "Customer A",
        "name": "Bus + Auto",
        "pickup_time": 20,
        "costs": [0, 15, 80, 80]
    },
    {
        "driver": "Driver 2",
        "customer": "Customer B",
        "name": "Bus",
        "pickup_time": 35,
        "costs": [0, 10, 20, 30, 40, 50, 50]
    }
]

candidates = []

# Evaluate every possible assignment

print("\n===== MULTI-DRIVER ANALYSIS =====")

for option in options:

    result = evaluate_route(option)

    result["driver"] = option["driver"]
    result["customer"] = option["customer"]

    if result["eligible"]:
        candidates.append(result)

    print(
        option["driver"],
        "->",
        option["customer"]
    )

    print("Expected income:",
          round(result["income"], 2))

    print("Eligible:", result["eligible"])


customers = ["Customer A", "Customer B"]


# BASELINE - GREEDY ALLOCATION

greedy_assignments = []
used_drivers = set()
remaining_budget = total_company_budget

for customer in customers:

    available = [
        c for c in candidates
        if c["customer"] == customer
        and c["driver"] not in used_drivers
        and c["company_cost"] <= remaining_budget
    ]

    if available:

        selected = max(
            available,
            key=lambda c: c["income"]
        )

        greedy_assignments.append(selected)
        used_drivers.add(selected["driver"])
        remaining_budget -= selected["company_cost"]


# DRIVERFLOW - JOINT OPTIMISATION

customer_options = []

for customer in customers:

    choices = [
        c for c in candidates
        if c["customer"] == customer
    ]

    # None allows a customer to remain unassigned
    customer_options.append([None] + choices)

best_assignments = []
best_score = (0, 0)

for combination in product(*customer_options):

    assignments = [
        c for c in combination
        if c is not None
    ]

    drivers = [
        c["driver"] for c in assignments
    ]

    # Prevent assigning one driver twice
    if len(drivers) != len(set(drivers)):
        continue

    company_expense = sum(
        c["company_cost"] for c in assignments
    )

    if company_expense > total_company_budget:
        continue

    total_income = sum(
        c["income"] for c in assignments
    )

    # Prioritise booking count, then earnings
    score = (len(assignments), total_income)

    if score > best_score:

        best_score = score
        best_assignments = assignments


# DISPLAY RESULTS

def show_results(title, assignments):

    print("\n=====", title, "=====")

    for assignment in assignments:

        print(
            assignment["driver"],
            "->",
            assignment["customer"]
        )

    print("Bookings assigned:", len(assignments))

    print("Total expected driver income:",
          round(sum(
              a["income"] for a in assignments
          ), 2))

    print("Expected company expense:",
          round(sum(
              a["company_cost"] for a in assignments
          ), 2))


show_results(
    "GREEDY ALLOCATION",
    greedy_assignments
)

show_results(
    "DRIVERFLOW JOINT ALLOCATION",
    best_assignments
)
