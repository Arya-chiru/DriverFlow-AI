
print("===== DRIVERFLOW AI - VERSION 0.1 =====")

# INITIAL VARIABLES

booking_earnings = 300
transport_cost = 80
cancellation_compensation = 50
cancellation_probability = 0.20
risk_tolerance = 20
company_budget = 5
minimum_income = 150
maximum_waiting_time = 25


# EXPERIMENT 01 - DRIVER NET EARNINGS

completed_income = booking_earnings - transport_cost

cancelled_income = (
    cancellation_compensation - transport_cost
)

print("\n--- EXPERIMENT 01 ---")
print("Completed booking:", completed_income)
print("Cancelled booking:", cancelled_income)


# EXPERIMENT 02 - EXPECTED INCOME

completion_probability = 1 - cancellation_probability

expected_income = (
    completion_probability * completed_income
    + cancellation_probability * cancelled_income
)

print("\n--- EXPERIMENT 02 ---")
print("Expected income:", round(expected_income, 2))


# EXPERIMENT 03 - BREAK-EVEN PROBABILITY

print("\n--- EXPERIMENT 03 ---")

if booking_earnings > cancellation_compensation:

    break_even_probability = (
        (booking_earnings - transport_cost)
        / (booking_earnings - cancellation_compensation)
    )

    print(
        "Break-even probability:",
        round(break_even_probability * 100, 2), "%"
    )

else:
    print("Standard break-even formula not applicable")


# EXPERIMENT 04 - FINANCIAL RISK ASSESSMENT

potential_loss = max(
    0, transport_cost - cancellation_compensation
)

print("\n--- EXPERIMENT 04 ---")
print("Potential loss:", potential_loss)
print("Risk tolerance:", risk_tolerance)

if potential_loss <= risk_tolerance and expected_income > 0:
    print("Booking recommended")
else:
    print("Booking not recommended")


# EXPERIMENT 05 - ADAPTIVE CANCELLATION COMPENSATION

additional_compensation = max(
    0,
    transport_cost
    - cancellation_compensation
    - risk_tolerance
)

new_compensation = (
    cancellation_compensation
    + additional_compensation
)

print("\n--- EXPERIMENT 05 ---")
print("Additional compensation:", additional_compensation)
print("Revised compensation:", new_compensation)


# EXPERIMENT 06 - COMPANY BUDGET OPTIMISATION

expected_company_cost = (
    cancellation_probability
    * additional_compensation
)

print("\n--- EXPERIMENT 06 ---")
print("Expected company cost:", round(expected_company_cost, 2))

if expected_company_cost <= company_budget:
    print("Compensation within company budget")
else:
    print("Alternative driver or route required")


# EXPERIMENT 07 - MAXIMUM TRANSPORTATION COST

if cancellation_probability > 0:

    max_transport_cost = (
        cancellation_compensation
        + risk_tolerance
        + company_budget / cancellation_probability
    )

else:
    max_transport_cost = float("inf")

print("\n--- EXPERIMENT 07 ---")
print("Maximum transport cost:", max_transport_cost)


# EXPERIMENT 08 - INTELLIGENT ROUTE SELECTION

# Route name, cost, arrival time, cancellation probability

routes = [
    ["Walking", 0, 45, 0.45],
    ["Bus", 15, 30, 0.35],
    ["Metro + Auto", 45, 20, 0.25],
    ["Auto", 80, 15, 0.20],
    ["Cab", 150, 12, 0.15]
]

best_route = None
best_income = 0

print("\n--- EXPERIMENT 08 ---")

for route in routes:

    name, cost, time, probability = route

    extra = max(
        0,
        cost - cancellation_compensation - risk_tolerance
    )

    company_cost = probability * extra

    income = (
        (1 - probability) * booking_earnings
        + probability * (cancellation_compensation + extra)
        - cost
    )

    revised_loss = max(
        0, cost - cancellation_compensation - extra
    )

    print("\nRoute:", name)
    print("Transportation cost:", cost)
    print("Arrival time:", time, "minutes")
    print("Cancellation probability:", probability * 100, "%")
    print("Expected income:", round(income, 2))
    print("Additional compensation:", extra)
    print("Expected company cost:", round(company_cost, 2))
    print("Potential cancellation loss:", revised_loss)

    if (
        company_cost <= company_budget
        and income >= minimum_income
        and time <= maximum_waiting_time
        and revised_loss <= risk_tolerance
    ):

        print("Status: Eligible")

        if income > best_income:
            best_income = income
            best_route = name

    else:
        print("Status: Not eligible")


# FINAL RECOMMENDATION

print("\n===== FINAL RECOMMENDATION =====")

if best_route is not None:
    print("Best route:", best_route)
    print("Expected earnings:", round(best_income, 2))
else:
    print("No feasible transportation route found")

# EXPERIMENT 09 - NET HOURLY EARNINGS

booking_duration = 60

best_hourly_route = None
best_hourly_income = float("-inf")

print("\n--- EXPERIMENT 09 ---")

for route in routes:

    name, cost, time, probability = route

    extra = max(
        0,
        cost - cancellation_compensation - risk_tolerance
    )

    company_cost = probability * extra

    income = (
        (1 - probability) * booking_earnings
        + probability * (cancellation_compensation + extra)
        - cost
    )

    revised_loss = max(
        0, cost - cancellation_compensation - extra
    )

    # Time invested if booking is completed
    completed_time = time + booking_duration

    # Assume cancellation occurs halfway through pickup
    cancelled_time = time / 2

    # Expected time invested
    expected_time = (
        (1 - probability) * completed_time
        + probability * cancelled_time
    )

    hourly_income = 60 * income / expected_time

    print("\nRoute:", name)
    print("Expected income:", round(income, 2))
    print("Expected time:", round(expected_time, 2))
    print("Hourly earnings:", round(hourly_income, 2))

    if (
        company_cost <= company_budget
        and income >= minimum_income
        and time <= maximum_waiting_time
        and revised_loss <= risk_tolerance
    ):

        print("Status: Eligible")

        if hourly_income > best_hourly_income:
            best_hourly_income = hourly_income
            best_hourly_route = name

    else:
        print("Status: Not eligible")

print("\n===== HOURLY EARNINGS OPTIMISATION =====")

if best_hourly_route is not None:
    print("Best route:", best_hourly_route)
    print("Hourly earnings:", round(best_hourly_income, 2))
else:
    print("No feasible route found")


# EXPERIMENT 10 - TIME-DEPENDENT CANCELLATION

# Stage name, conditional cancellation risk,
# accumulated transportation cost

journey_stages = [
    ["Before boarding bus", 0.05, 0],
    ["Bus journey", 0.10, 15],
    ["Auto journey", 0.20, 80]
]

survival_probability = 1.0
total_cancellation_probability = 0
expected_financial_loss = 0

print("\n--- EXPERIMENT 10 ---")

for stage in journey_stages:

    name, conditional_risk, accumulated_cost = stage

    # Probability of cancellation at this stage
    stage_cancellation = (
        survival_probability * conditional_risk
    )

    # Financial loss if cancelled at this stage
    stage_loss = max(
        0,
        accumulated_cost - cancellation_compensation
    )

    # Probability-weighted financial loss
    expected_stage_loss = (
        stage_cancellation * stage_loss
    )

    expected_financial_loss += expected_stage_loss

    total_cancellation_probability += stage_cancellation

    # Update probability of reaching next stage
    survival_probability *= (1 - conditional_risk)

    print("\nStage:", name)

    print(
        "Cancellation probability:",
        round(stage_cancellation * 100, 2), "%"
    )

    print("Accumulated cost:", accumulated_cost)
    print("Potential financial loss:", stage_loss)

    print(
        "Expected financial loss:",
        round(expected_stage_loss, 2)
    )


print("\n===== JOURNEY RISK ANALYSIS =====")

print(
    "Total cancellation probability:",
    round(total_cancellation_probability * 100, 2), "%"
)

print(
    "Pickup completion probability:",
    round(survival_probability * 100, 2), "%"
)

print(
    "Total expected financial loss:",
    round(expected_financial_loss, 2)
)


# EXPERIMENT 11 - DYNAMIC CANCELLATION COMPENSATION

survival_probability = 1.0
dynamic_company_cost = 0
dynamic_driver_loss = 0

print("\n--- EXPERIMENT 11 ---")

for stage in journey_stages:

    name, conditional_risk, accumulated_cost = stage

    stage_probability = (
        survival_probability * conditional_risk
    )

    # Minimum additional compensation
    extra = max(
        0,
        accumulated_cost
        - cancellation_compensation
        - risk_tolerance
    )

    revised_compensation = (
        cancellation_compensation + extra
    )

    # Remaining financial loss
    revised_loss = max(
        0,
        accumulated_cost - revised_compensation
    )

    # Expected additional company expense
    company_expense = stage_probability * extra

    dynamic_company_cost += company_expense

    dynamic_driver_loss += (
        stage_probability * revised_loss
    )

    survival_probability *= (1 - conditional_risk)

    print("\nStage:", name)
    print("Accumulated cost:", accumulated_cost)
    print("Additional compensation:", extra)
    print("Revised compensation:", revised_compensation)
    print("Driver's potential loss:", revised_loss)

    print(
        "Expected company expense:",
        round(company_expense, 2)
    )


# Compare against fixed additional compensation

maximum_journey_cost = max(
    stage[2] for stage in journey_stages
)

fixed_extra = max(
    0,
    maximum_journey_cost
    - cancellation_compensation
    - risk_tolerance
)

fixed_company_cost = (
    (1 - survival_probability) * fixed_extra
)

company_savings = (
    fixed_company_cost - dynamic_company_cost
)

print("\n===== COMPENSATION ANALYSIS =====")

print("Fixed company cost:", round(fixed_company_cost, 2))

print("Dynamic company cost:", round(dynamic_company_cost, 2))

print("Company savings:", round(company_savings, 2))

print(
    "Expected driver financial loss:",
    round(dynamic_driver_loss, 2)
)

if fixed_company_cost > 0:

    savings_percentage = (
        company_savings / fixed_company_cost
    ) * 100

    print(
        "Percentage savings:",
        round(savings_percentage, 2), "%"
    )

if dynamic_company_cost <= company_budget:
    print("Company budget satisfied")
else:
    print("Company budget exceeded")


# EXPERIMENT 12 - DYNAMIC ROUTE OPTIMISATION

dynamic_routes = [
    {
        "name": "Direct Transport",
        "cost": 80,
        "time": 20,
        "stages": [
            [0.05, 80],
            [0.10, 80],
            [0.20, 80]
        ]
    },
    {
        "name": "Bus + Auto",
        "cost": 80,
        "time": 20,
        "stages": [
            [0.05, 0],
            [0.10, 15],
            [0.20, 80]
        ]
    }
]

best_dynamic_route = None
best_dynamic_income = float("-inf")

print("\n--- EXPERIMENT 12 ---")

for route in dynamic_routes:

    survival = 1.0

    expected_cancelled_income = 0
    expected_company_expense = 0
    expected_driver_loss = 0
    maximum_driver_loss = 0

    for stage in route["stages"]:

        conditional_risk, accumulated_cost = stage

        # Probability of cancellation at this stage
        stage_probability = (
            survival * conditional_risk
        )

        # Calculate additional compensation
        extra = max(
            0,
            accumulated_cost
            - cancellation_compensation
            - risk_tolerance
        )

        # Driver income if cancelled
        stage_income = (
            cancellation_compensation
            + extra
            - accumulated_cost
        )

        # Financial loss if cancelled
        stage_loss = max(0, -stage_income)

        expected_cancelled_income += (
            stage_probability * stage_income
        )

        expected_company_expense += (
            stage_probability * extra
        )

        expected_driver_loss += (
            stage_probability * stage_loss
        )

        maximum_driver_loss = max(
            maximum_driver_loss,
            stage_loss
        )

        # Update survival probability
        survival *= (1 - conditional_risk)

    # Income if booking is completed
    completed_net_income = (
        booking_earnings - route["cost"]
    )

    # Combine completed and cancelled outcomes
    total_expected_income = (
        survival * completed_net_income
        + expected_cancelled_income
    )

    print("\nRoute:", route["name"])

    print(
        "Cancellation probability:",
        round((1 - survival) * 100, 2), "%"
    )

    print(
        "Expected driver income:",
        round(total_expected_income, 3)
    )

    print(
        "Expected company expense:",
        round(expected_company_expense, 2)
    )

    print(
        "Expected driver loss:",
        round(expected_driver_loss, 2)
    )

    print("Maximum driver loss:", maximum_driver_loss)

    # Check all constraints
    if (
        expected_company_expense <= company_budget
        and total_expected_income >= minimum_income
        and route["time"] <= maximum_waiting_time
        and maximum_driver_loss <= risk_tolerance
    ):

        print("Status: Eligible")

        if total_expected_income > best_dynamic_income:

            best_dynamic_income = total_expected_income
            best_dynamic_route = route["name"]

    else:

        print("Status: Not eligible")


print("\n===== DYNAMIC ROUTE RECOMMENDATION =====")

if best_dynamic_route is not None:

    print("Best route:", best_dynamic_route)

    print(
        "Expected income:",
        round(best_dynamic_income, 3)
    )

else:

    print("No feasible route found")

