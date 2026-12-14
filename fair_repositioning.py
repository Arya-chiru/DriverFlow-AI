
import pandas as pd

from collective_repositioning import (
    zones,
    zone_value,
    TOTAL_DRIVERS,
    stay_value,
    optimal_value
)

# EXPERIMENT 23 - FAIRNESS-AWARE OPTIMISATION

baseline_income = stay_value / TOTAL_DRIVERS


def fair_optimisation(minimum_earnings):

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

                value = zone_value(zone, n)

                # NEW FAIRNESS CONSTRAINT

                if n > 0:

                    individual_income = value / n

                    if individual_income < minimum_earnings - 1e-9:
                        continue

                previous_value, allocation = (
                    dp[previous_drivers]
                )

                total_value = previous_value + value

                if total_value > best_value:

                    best_value = total_value

                    best_allocation = allocation + [n]

            if best_allocation is not None:

                new_dp[total] = (
                    best_value,
                    best_allocation
                )

        dp = new_dp

    return dp.get(TOTAL_DRIVERS)


# RUN FAIRNESS OPTIMISATION

solution = fair_optimisation(baseline_income)

print("\n===== FAIRNESS-AWARE REPOSITIONING =====")

print(
    "Minimum expected earnings:",
    round(baseline_income, 2)
)

if solution is None:

    print("No feasible allocation")

else:

    fair_value, allocation = solution

    results = []

    for zone, n in zip(zones, allocation):

        value = zone_value(zone, n)

        individual_income = (
            value / n if n else None
        )

        results.append({
            "Location": zone["name"],
            "Assigned Drivers": n,
            "Individual Income": individual_income,
            "Total Expected Income": value
        })

    df = pd.DataFrame(results)

    print("\n", df.round(2).to_string(index=False))

    print(
        "\nOriginal optimal value:",
        round(optimal_value, 2)
    )

    print(
        "Fair allocation value:",
        round(fair_value, 2)
    )

    fairness_cost = optimal_value - fair_value

    print(
        "Cost of fairness:",
        round(fairness_cost, 2)
    )

    print(
        "Improvement over staying:",
        round(fair_value - stay_value, 2)
    )

    print(
        "Lowest individual expected income:",
        round(df["Individual Income"].min(), 2)
    )

    df.to_csv(
        "fair_repositioning_results.csv",
        index=False
    )


# TEST DIFFERENT FAIRNESS REQUIREMENTS

print("\n===== FAIRNESS SENSITIVITY =====")

for minimum in [40, 45, 50, 55, 60, 65, 70]:

    result = fair_optimisation(minimum)

    if result is None:

        print(
            "Minimum income:", minimum,
            "| No feasible allocation"
        )

    else:

        value, allocation = result

        print(
            "Minimum income:", minimum,
            "| Total value:", round(value, 2),
            "| Allocation:", allocation
        )
