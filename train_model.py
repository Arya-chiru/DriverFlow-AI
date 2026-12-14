
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report,
    ConfusionMatrixDisplay,
    roc_auc_score,
    brier_score_loss
)

# Load dataset

df = pd.read_csv("synthetic_bookings.csv")

# Input features

X = df[[
    "pickup_time",
    "traffic",
    "scheduled"
]]

# Target variable

y = df["cancelled"]

# Split dataset into training and testing sets

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Create machine learning model

model = LogisticRegression(max_iter=1000)

# Train the model

model.fit(X_train, y_train)

# Make predictions

predictions = model.predict(X_test)

probabilities = model.predict_proba(X_test)[:, 1]

# Evaluate the model

print("\n===== DRIVERFLOW ML MODEL =====")

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print(
    "Accuracy:",
    round(accuracy_score(y_test, predictions) * 100, 2),
    "%"
)

print(
    "ROC-AUC:",
    round(roc_auc_score(y_test, probabilities), 4)
)

print(
    "Brier score:",
    round(brier_score_loss(y_test, probabilities), 4)
)

print("\nConfusion Matrix:")

print(confusion_matrix(y_test, predictions))

print("\nClassification Report:")

print(classification_report(y_test, predictions))

# Display learned mathematical weights

print("\n===== LEARNED MATHEMATICAL MODEL =====")

print("Bias:", model.intercept_[0])

for feature, weight in zip(X.columns, model.coef_[0]):

    print(feature, ":", weight)

# Predict cancellation for a new booking

new_booking = pd.DataFrame({
    "pickup_time": [20],
    "traffic": [1],
    "scheduled": [0]
})

cancellation_risk = model.predict_proba(
    new_booking
)[0][1]

print("\n===== NEW BOOKING PREDICTION =====")

print("Pickup time: 20 minutes")
print("Traffic: Medium")
print("Booking type: Instant")

print(
    "Cancellation probability:",
    round(cancellation_risk * 100, 2),
    "%"
)

# Visualise confusion matrix

ConfusionMatrixDisplay.from_predictions(
    y_test,
    predictions
)

plt.title("DriverFlow Cancellation Prediction")
plt.show()
