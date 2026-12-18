
import duckdb
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "processed" / "finopsflow.duckdb"

OUTPUT_DIR = PROJECT_DIR / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

connection = duckdb.connect(str(DB_PATH))

query = """
SELECT
    CAST(ChargePeriodStart AS DATE) AS usage_date,
    SUM(PricingQuantity) AS total_quantity,
    SUM(BilledCost) AS total_cost
FROM azure_actual
WHERE ResourceName = 'havencapacity'
  AND ServiceName =
      'Fabric Capacity - Available Capacity Usage - CU - US West 2'
GROUP BY CAST(ChargePeriodStart AS DATE)
ORDER BY usage_date;
"""

result = connection.execute(query).fetchdf()
connection.close()

# ---------------------------------
# Chart 1: Daily Billed Cost
# ---------------------------------

plt.figure(figsize=(12, 6))

plt.plot(
    result["usage_date"],
    result["total_cost"],
    marker="o",
    linewidth=2,
    label="Daily Billed Cost"
)

plt.title("Fabric Capacity - Daily Billed Cost")
plt.xlabel("Usage Date")
plt.ylabel("Billed Cost (USD)")
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

cost_path = OUTPUT_DIR / "fabric_daily_cost.png"
plt.savefig(cost_path, dpi=300)

# ---------------------------------
# Chart 2: Daily Consumption
# ---------------------------------

plt.figure(figsize=(12, 6))

plt.plot(
    result["usage_date"],
    result["total_quantity"],
    marker="s",
    linewidth=2,
    linestyle="--",
    label="Daily Consumption"
)

plt.title("Fabric Capacity - Daily Consumption")
plt.xlabel("Usage Date")
plt.ylabel("Pricing Quantity (Hours)")
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

consumption_path = OUTPUT_DIR / "fabric_daily_consumption.png"
plt.savefig(consumption_path, dpi=300)

print("Both charts generated successfully!")
print(f"Cost chart: {cost_path}")
print(f"Consumption chart: {consumption_path}")

plt.show()
