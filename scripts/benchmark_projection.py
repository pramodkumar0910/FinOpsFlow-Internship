
import csv
import statistics
import subprocess
import time
from pathlib import Path

DATABASE = "finopsflow_benchmark"
TABLE = "cloud_costs"

WARMUP_RUNS = 3
BENCHMARK_RUNS = 20

QUERY = f"""
SELECT
    toStartOfMonth(ChargePeriodStart) AS month,
    sum(EffectiveCost) AS total_cost
FROM {DATABASE}.{TABLE}
GROUP BY month
ORDER BY month
FORMAT Null
"""

def run_benchmark(projection_enabled):
    query = (
        QUERY
        + f"\nSETTINGS optimize_use_projections = {projection_enabled}"
    )

    start_time = time.perf_counter()

    result = subprocess.run(
        ["clickhouse-client", "--query", query],
        capture_output=True,
        text=True
    )

    elapsed_time = time.perf_counter() - start_time

    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    return elapsed_time


def main():
    print("\nFINOPSFLOW - PROJECTION BENCHMARK")
    print("=" * 45)

    # Warm-up runs
    print("\nPerforming warm-up runs...")

    for _ in range(WARMUP_RUNS):
        run_benchmark(0)
        run_benchmark(1)

    results = {
        "Without Projection": [],
        "With Projection": []
    }

    print("\nRunning performance benchmarks...")

    # Alternate execution order
    for run in range(BENCHMARK_RUNS):
        order = [0, 1] if run % 2 == 0 else [1, 0]

        for enabled in order:
            elapsed = run_benchmark(enabled)

            name = (
                "With Projection"
                if enabled == 1
                else "Without Projection"
            )

            results[name].append(elapsed)

            print(
                f"Run {run + 1} | {name}: "
                f"{elapsed:.4f} seconds"
            )

    # Calculate statistics
    baseline = results["Without Projection"]
    optimized = results["With Projection"]

    baseline_avg = statistics.mean(baseline)
    optimized_avg = statistics.mean(optimized)

    baseline_median = statistics.median(baseline)
    optimized_median = statistics.median(optimized)

    improvement = (
        (baseline_median - optimized_median)
        / baseline_median
    ) * 100

    speedup = baseline_median / optimized_median

    # Save individual benchmark results
    output_file = Path("results/projection_benchmark.csv")

    with output_file.open("w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow(["Mode", "Run", "Execution_Time_Seconds"])

        for name, timings in results.items():
            for run, elapsed in enumerate(timings, start=1):
                writer.writerow([name, run, f"{elapsed:.6f}"])

    # Display summary
    print("\n" + "=" * 45)
    print("BENCHMARK SUMMARY")
    print("=" * 45)

    print(f"Baseline average:  {baseline_avg:.4f} seconds")
    print(f"Optimized average: {optimized_avg:.4f} seconds")

    print(f"Baseline median:   {baseline_median:.4f} seconds")
    print(f"Optimized median:  {optimized_median:.4f} seconds")

    print(f"Performance improvement: {improvement:.2f}%")
    print(f"Speedup: {speedup:.2f}x")

    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    main()

