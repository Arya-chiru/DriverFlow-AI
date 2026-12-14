import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("synthetic_bookings.csv")

print("===== DRIVERFLOW DATA ANALYSIS =====")

print("\nFirst five bookings:")
print(df.head())

print("\nDataset dimensions:")
print(df.shape)

print("\nOverall cancellation rate:")
print(df["cancelled"].mean() * 100)

pickup_analysis = (
    df.groupby("pickup_time")["cancelled"].mean() * 100
)

traffic_analysis = (
    df.groupby("traffic")["cancelled"].mean() * 100
)

scheduled_analysis = (
    df.groupby("scheduled")["cancelled"].mean() * 100
)

print("\nCancellation by pickup time:")
print(pickup_analysis)

print("\nCancellation by traffic:")
print(traffic_analysis)

print("\nCancellation by booking type:")
print(scheduled_analysis)

plt.figure()
pickup_analysis.plot(marker="o")
plt.title("Pickup Time vs Cancellation Rate")
plt.xlabel("Pickup Time (Minutes)")
plt.ylabel("Cancellation Rate (%)")
plt.grid(True)

plt.figure()
traffic_analysis.plot(kind="bar")
plt.title("Traffic vs Cancellation Rate")
plt.xlabel("Traffic Level")
plt.ylabel("Cancellation Rate (%)")

plt.figure()
scheduled_analysis.plot(kind="bar")
plt.title("Booking Type vs Cancellation Rate")
plt.ylabel("Cancellation Rate (%)")

plt.show()