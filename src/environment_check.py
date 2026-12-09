
import sys
import duckdb
import pandas as pd
import pyarrow as pa

print("FINOPSFLOW - ENVIRONMENT CHECK")
print("--------------------------------")

print("Python version:", sys.version.split()[0])
print("DuckDB version:", duckdb.__version__)
print("Pandas version:", pd.__version__)
print("PyArrow version:", pa.__version__)

print("\nAll libraries imported successfully!")
