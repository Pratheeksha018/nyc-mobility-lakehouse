import pandas as pd

# Load the file
df = pd.read_parquet("data/yellow_2024-01.parquet")
print("Shape:", df.shape)

# Question 1: average fare and tip by pickup hour
df["pickup_hour"] = df["tpep_pickup_datetime"].dt.hour
q1 = df.groupby("pickup_hour")[["fare_amount", "tip_amount"]].mean().round(2)
print("\nQ1: Average fare and tip by hour")
print(q1)

# Question 2: top 10 pickup zones by trip count
q2 = df["PULocationID"].value_counts().head(10)
print("\nQ2: Top 10 pickup zones")
print(q2)

# Question 3: how many rows are bad?
bad = df[
    (df["fare_amount"] <= 0)
    | (df["trip_distance"] <= 0)
    | (df["tpep_dropoff_datetime"] <= df["tpep_pickup_datetime"])
]
print(f"\nQ3: Bad rows: {len(bad)} of {len(df)} ({len(bad)/len(df):.2%})")
