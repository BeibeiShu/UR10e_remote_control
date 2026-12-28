import pandas as pd

df = pd.read_csv("joint3_cloud_latency_ursim.csv")
x = df["latency_ms"]

print("Count:", len(x))
print("Mean:", x.mean())
print("Median:", x.median())
print("Std:", x.std())
print("Min:", x.min())
print("P95:", x.quantile(0.95))
print("P99:", x.quantile(0.99))
print("Max:", x.max())
print("Success rate:", df["success"].mean() * 100, "%")


