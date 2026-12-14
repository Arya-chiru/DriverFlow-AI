
import numpy as np

from scipy.optimize import milp
from scipy.optimize import Bounds
from scipy.optimize import LinearConstraint

from dispatch import candidates, total_company_budget


# EXPERIMENT 17 - INTEGER LINEAR PROGRAMMING

def optimise_dispatch(candidates, budget):

    if not candidates:
        return []

    n = len(candidates)

    drivers = sorted(set(
        c["driver"] for c in candidates
    ))

    customers = sorted(set(
        c["customer"] for c in candidates
    ))

    rows = []
    lower = []
    upper = []

    # CONSTRAINT 1
    # Each driver receives at most one booking

    for driver in drivers:

        rows.append([
            int(c["driver"] == driver)
            for c in candidates
        ])

        lower.append(0)
        upper.append(1)

    # CONSTRAINT 2
    # Each customer receives at most one driver

    for customer in customers:

        rows.append([
            int(c["customer"] == customer)
            for c in candidates
        ])

        lower.append(0)
        upper.append(1)

    # CONSTRAINT 3
    # Company compensation budget

    rows.append([
        c["company_cost"] for c in candidates
    ])

    lower.append(0)
    upper.append(budget)

    # Decision variables must be 0 or 1

    bounds = Bounds(
        np.zeros(n),
        np.ones(n)
    )

    integrality = np.ones(n)

    constraints = LinearConstraint(
        np.array(rows),
        lower,
        upper
    )

    # PHASE 1
    # Maximise the number of assignments

    result = milp(
        c=-np.ones(n),
        integrality=integrality,
        bounds=bounds,
        constraints=constraints
    )

    if not result.success:

        raise RuntimeError(result.message)

    maximum_bookings = int(
        round(np.sum(result.x))
    )

    # PHASE 2
    # Keep maximum booking count fixed

    rows.append([1] * n)

    lower.append(maximum_bookings)
    upper.append(maximum_bookings)

    constraints = LinearConstraint(
        np.array(rows),
        lower,
        upper
    )

    # Maximise total expected earnings

    earnings = np.array([
        c["income"] for c in candidates
    ])

    result = milp(
        c=-earnings,
        integrality=integrality,
        bounds=bounds,
        constraints=constraints,
        options={"mip_rel_gap": 0.0}
    )

    if not result.success:

        raise RuntimeError(result.message)

    selected = [
        candidates[i]
        for i in range(n)
        if result.x[i] > 0.5
    ]

    return selected


# RUN THE OPTIMISATION ENGINE

assignments = optimise_dispatch(
    candidates,
    total_company_budget
)

print("\n===== DRIVERFLOW INTEGER OPTIMISATION =====")

for assignment in assignments:

    print(
        assignment["driver"],
        "->",
        assignment["customer"]
    )

print("Bookings assigned:", len(assignments))

print(
    "Total expected driver income:",
    round(sum(
        a["income"] for a in assignments
    ), 2)
)

print(
    "Expected company expense:",
    round(sum(
        a["company_cost"] for a in assignments
    ), 2)
)
