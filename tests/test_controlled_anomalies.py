import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

# Create controlled daily spending data
np.random.seed(42)

normal_costs = np.random.normal(
    loc=100,
    scale=5,
    size=100
)

# Add one deliberately abnormal spending value
abnormal_cost = 500

costs = np.append(normal_costs, abnormal_cost)

# Prepare model input
test_data = pd.DataFrame({
    "DailyCost": costs
})

test_data["LogDailyCost"] = np.log1p(
    test_data["DailyCost"]
)

# Train Isolation Forest
model = IsolationForest(
    contamination=0.02,
    n_estimators=100,
    random_state=42
)

model.fit(test_data[["LogDailyCost"]])

# Predict anomalies
test_data["Prediction"] = model.predict(
    test_data[["LogDailyCost"]]
)

test_data["DetectionStatus"] = test_data[
    "Prediction"
].map({
    1: "NORMAL",
    -1: "POTENTIAL_ANOMALY"
})

# Display abnormal record
print("\nControlled anomaly test result:")
print(
    test_data.tail(1).to_string(index=False)
)

# Verify detection
assert test_data.iloc[-1]["Prediction"] == -1

print("\nSUCCESS: Controlled spending spike detected!")