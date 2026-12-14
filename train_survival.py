
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss

# Load dataset
df = pd.read_csv("synthetic_bookings.csv")

features = [
    "pickup_time",
    "traffic",
    "scheduled",
    "elapsed_time"
]

# Split bookings before generating intervals
train, test = train_test_split(
    df,
    test_size=0.20,
    random_state=42,
    stratify=df["cancelled"]
)

# Convert bookings into five-minute intervals
def expand_bookings(bookings):

    records = []

    for booking in bookings.itertuples(index=False):

        for elapsed in range(0, booking.pickup_time, 5):

            event = int(
                booking.cancelled == 1
                and booking.cancellation_minute == elapsed + 5
            )

            records.append([
                booking.pickup_time,
                booking.traffic,
                booking.scheduled,
                elapsed,
                event
            ])

            if event == 1:
                break

    return pd.DataFrame(
        records,
        columns=features + ["event"]
    )


# Prepare training data
train_intervals = expand_bookings(train)

# Train survival model
model = LogisticRegression(max_iter=1000)

model.fit(
    train_intervals[features],
    train_intervals["event"]
)

print("\n===== DRIVERFLOW SURVIVAL MODEL =====")

print("Training bookings:", len(train))
print("Training intervals:", len(train_intervals))

print("\nLearned bias:", model.intercept_[0])

for feature, weight in zip(features, model.coef_[0]):
    print(feature, ":", weight)


# Evaluate overall cancellation probabilities
# using held-out bookings

test_records = []

for booking in test.itertuples(index=False):

    for elapsed in range(0, booking.pickup_time, 5):

        test_records.append([
            booking.booking_id,
            booking.pickup_time,
            booking.traffic,
            booking.scheduled,
            elapsed
        ])

test_intervals = pd.DataFrame(
    test_records,
    columns=["booking_id"] + features
)

test_intervals["survival"] = (
    1 - model.predict_proba(test_intervals[features])[:, 1]
)

test_probabilities = (
    1 - test_intervals.groupby("booking_id")["survival"].prod()
)

test_probabilities = test_probabilities.reindex(
    test["booking_id"]
)

print("\n===== MODEL EVALUATION =====")

print(
    "ROC-AUC:",
    round(roc_auc_score(
        test["cancelled"],
        test_probabilities
    ), 4)
)

print(
    "Brier score:",
    round(brier_score_loss(
        test["cancelled"],
        test_probabilities
    ), 4)
)


# Predict cancellation throughout a new journey

new_booking = pd.DataFrame({
    "pickup_time": [20, 20, 20, 20],
    "traffic": [1, 1, 1, 1],
    "scheduled": [0, 0, 0, 0],
    "elapsed_time": [0, 5, 10, 15]
})

probabilities = model.predict_proba(new_booking)[:, 1]

survival = 1.0

print("\n===== DYNAMIC CANCELLATION PREDICTION =====")

for elapsed, risk in zip(
    new_booking["elapsed_time"],
    probabilities
):

    stage_probability = survival * risk

    print("\nInterval:", elapsed, "-", elapsed + 5, "min")

    print(
        "Conditional risk:",
        round(risk * 100, 2), "%"
    )

    print(
        "Actual interval cancellation probability:",
        round(stage_probability * 100, 2), "%"
    )

    survival *= (1 - risk)

print("\nTotal cancellation probability:",
      round((1 - survival) * 100, 2), "%")

print("Pickup completion probability:",
      round(survival * 100, 2), "%")

# Save trained model for future experiments

joblib.dump(model, "survival_model.pkl")

print("\nModel saved successfully!")
