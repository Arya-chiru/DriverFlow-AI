
import random
import math
import csv

# Reproduce the same results every time
random.seed(42)

number_of_bookings = 10000
cancelled_bookings = 0

with open("synthetic_bookings.csv", "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "booking_id",
        "pickup_time",
        "traffic",
        "scheduled",
        "transport_cost",
        "cancelled",
        "cancellation_minute"
    ])

    for booking_id in range(1, number_of_bookings + 1):

        # Generate booking conditions
        traffic = random.randint(0, 2)

        pickup_time = random.randrange(5, 45, 5) + traffic * 5

        scheduled = random.randint(0, 1)

        transport_cost = random.randint(0, 150)

        cancelled = 0
        cancellation_minute = ""

        # Simulate the driver's journey
        for elapsed_time in range(0, pickup_time, 5):

            z = (
                -4.2
                + 0.035 * pickup_time
                + 0.35 * traffic
                - 0.6 * scheduled
                + 0.06 * elapsed_time
            )

            probability = 1 / (1 + math.exp(-z))

            # Determine whether cancellation occurs
            if random.random() < probability:

                cancelled = 1
                cancellation_minute = elapsed_time + 5

                cancelled_bookings += 1

                break

        # Save the booking record
        writer.writerow([
            booking_id,
            pickup_time,
            traffic,
            scheduled,
            transport_cost,
            cancelled,
            cancellation_minute
        ])

print("Dataset generated successfully!")
print("Total bookings:", number_of_bookings)
print("Cancelled bookings:", cancelled_bookings)

print(
    "Cancellation rate:",
    round(cancelled_bookings / number_of_bookings * 100, 2),
    "%"
)
