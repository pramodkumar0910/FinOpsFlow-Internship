import pandas as pd
from pathlib import Path
DATASET_PATH = Path("data/raw/azure/EA-Cost-Actual.csv")
def load_dataset():
    """
    Load the Azure billing dataset.
    """

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Azure dataset not found at: {DATASET_PATH}"
        )

    df = pd.read_csv(DATASET_PATH, low_memory=False)

    print("Azure billing dataset loaded successfully!")

    return df

def inspect_dataset(df):
    """
    Display the basic structure of the Azure dataset.
    """

    print("\nAZURE DATASET OVERVIEW")
    print("-------------------------")

    print("Total rows:", df.shape[0])
    print("Total columns:", df.shape[1])

    print("\nCOLUMN NAMES:")
    print(df.columns.tolist())

    print("\nFIRST 5 RECORDS:")
    print(df.head())


def main():
    """
    Execute the Azure dataset inspection.
    """

    df = load_dataset()

    inspect_dataset(df)


if __name__ == "__main__":
    main()