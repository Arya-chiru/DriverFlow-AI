
import streamlit as st
import pandas as pd
import math
import joblib
from pathlib import Path

BASE = Path(__file__).resolve().parent

st.set_page_config(
    page_title="DriverFlow AI",
    page_icon="🚘",
    layout="wide"
)

st.title("DriverFlow AI")

st.caption(
    "Risk-aware driver allocation and "
    "intelligent repositioning system"
)

st.info("Research prototype — Synthetic data")

tab1, tab2, tab3 = st.tabs([
    "Research Results",
    "Driver Repositioning",
    "Cancellation Intelligence"
])


# TAB 1 - RESEARCH RESULTS

with tab1:

    st.header("Integrated Simulation Results")

    summary = pd.read_csv(
        BASE / "city_simulation_summary.csv"
    ).set_index("Strategy")

    stay = summary.loc[
        "All Stay", "Net Driver Income"
    ]

    proposed = summary.loc[
        "Fair DriverFlow", "Net Driver Income"
    ]

    improvement = (
        (proposed - stay) / stay * 100
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Simulation Windows", "1,000")

    c2.metric(
        "Expected Group Income",
        f"₹{proposed:.2f}"
    )

    c3.metric(
        "Income Improvement",
        f"{improvement:.2f}%"
    )

    st.subheader("Driver Earnings Comparison")

    st.bar_chart(
        summary["Net Driver Income"]
    )

    st.subheader("Completed Bookings")

    st.bar_chart(summary["Completed"])

    st.subheader("Drivers Experiencing Losses")

    st.bar_chart(summary["Drivers With Loss"])

    st.dataframe(summary.round(2))

    st.warning(
        "Higher expected earnings do not "
        "guarantee protection against losses."
    )


# TAB 2 - DRIVER REPOSITIONING

with tab2:

    st.header("Intelligent Driver Repositioning")

    forecast = pd.read_csv(
        BASE / "demand_predictions.csv"
    )

    total_drivers = st.slider(
        "Number of participating drivers",
        1, 100, 20
    )

    income = st.slider(
        "Expected net booking income (₹)",
        50.0, 400.0, 167.61
    )

    fairness = st.checkbox(
        "Enable fairness protection",
        value=True
    )

    conditions = {
        "Park Street": [24, 35, 25],
        "New Town": [6, 25, 15],
        "Salt Lake": [12, 0, 0],
        "Ballygunge": [4, 60, 35],
        "Alipore": [3, 55, 40]
    }

    zones = []

    with st.expander("Adjust zone conditions"):

        for row in forecast.itertuples(index=False):

            zone = row.zone

            drivers, cost, time = conditions[zone]

            st.subheader(zone)

            a, b, c, d = st.columns(4)

            demand = a.number_input(
                "Hourly demand",
                min_value=0.0,
                value=float(row.predicted_bookings),
                key=zone + "_demand"
            )

            drivers = b.number_input(
                "Background drivers",
                min_value=0,
                value=drivers,
                key=zone + "_drivers"
            )

            cost = c.number_input(
                "Relocation cost",
                min_value=0,
                value=cost,
                key=zone + "_cost"
            )

            time = d.number_input(
                "Travel minutes",
                min_value=0,
                max_value=60,
                value=time,
                key=zone + "_time"
            )

            zones.append({
                "name": zone,
                "demand": demand,
                "drivers": drivers,
                "cost": cost,
                "time": time
            })


    def probability(zone, n):

        if n == 0:
            return 0

        rate = (
            zone["demand"]
            / (zone["drivers"] + n)
            * (60 - zone["time"]) / 60
        )

        return 1 - math.exp(-rate)


    def zone_value(zone, n):

        if n == 0:
            return 0

        return n * (
            probability(zone, n) * income
            - zone["cost"]
        )


    current_zone = next(
        z for z in zones
        if z["name"] == "Salt Lake"
    )

    stay_value = zone_value(
        current_zone, total_drivers
    )

    minimum_income = (
        stay_value / total_drivers
    )

    # Dynamic programming optimisation

    dp = {0: (0, [])}

    for zone in zones:

        next_dp = {}

        for used, state in dp.items():

            previous_value, allocation = state

            for n in range(
                total_drivers - used + 1
            ):

                value = zone_value(zone, n)

                if fairness and n > 0:

                    if value / n < minimum_income - 1e-9:
                        continue

                count = used + n

                score = previous_value + value

                if (
                    count not in next_dp
                    or score > next_dp[count][0]
                ):

                    next_dp[count] = (
                        score,
                        allocation + [n]
                    )

        dp = next_dp

    solution = dp.get(total_drivers)

    if solution is None:

        st.error("No feasible allocation")

    else:

        optimal_value, allocation = solution

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Expected Group Earnings",
            f"₹{optimal_value:.2f}"
        )

        c2.metric(
            "Value of Staying",
            f"₹{stay_value:.2f}"
        )

        c3.metric(
            "Expected Additional Earnings",
            f"₹{optimal_value - stay_value:.2f}"
        )

        records = []

        for zone, n in zip(zones, allocation):

            value = zone_value(zone, n)

            records.append({
                "Location": zone["name"],
                "Assigned Drivers": n,
                "Booking Probability (%)":
                    probability(zone, n) * 100
                    if n else None,
                "Expected Individual Income":
                    value / n if n else None,
                "Total Expected Income": value
            })

        result = pd.DataFrame(records)

        st.subheader("Recommended Driver Distribution")

        st.bar_chart(
            result.set_index("Location")[
                "Assigned Drivers"
            ]
        )

        st.dataframe(result.round(2))


# TAB 3 - CANCELLATION INTELLIGENCE

with tab3:

    st.header("Cancellation Risk Predictor")

    model = joblib.load(
        BASE / "survival_model.pkl"
    )

    pickup_time = st.slider(
        "Estimated pickup time",
        5, 50, 20, step=5
    )

    traffic = st.selectbox(
        "Traffic conditions",
        [0, 1, 2],
        format_func=lambda x: [
            "Low", "Medium", "High"
        ][x]
    )

    scheduled = int(
        st.checkbox("Scheduled booking")
    )

    elapsed = list(
        range(0, pickup_time, 5)
    )

    features = pd.DataFrame({
        "pickup_time": pickup_time,
        "traffic": traffic,
        "scheduled": scheduled,
        "elapsed_time": elapsed
    })

    risks = model.predict_proba(features)[:, 1]

    survival = 1.0

    records = []

    for minute, risk in zip(elapsed, risks):

        stage_probability = survival * risk

        records.append({
            "Elapsed Minutes": minute,
            "Conditional Risk (%)": risk * 100,
            "Cancellation Probability (%)":
                stage_probability * 100
        })

        survival *= 1 - risk

    c1, c2 = st.columns(2)

    c1.metric(
        "Cancellation Probability",
        f"{(1 - survival) * 100:.2f}%"
    )

    c2.metric(
        "Pickup Completion Probability",
        f"{survival * 100:.2f}%"
    )

    risk_df = pd.DataFrame(records)

    st.line_chart(
        risk_df.set_index("Elapsed Minutes")[
            "Conditional Risk (%)"
        ]
    )

    st.dataframe(risk_df.round(2))

    st.caption(
        "Predictions are generated by our "
        "synthetic-data survival model."
    )
