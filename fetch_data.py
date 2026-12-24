from pathlib import Path
import sqlite3
import kagglehub
import pandas as pd

# ---- Configuration ------------------------------------------------------------

DATASET_HANDLE = "uciml/red-wine-quality-cortez-et-al-2009"
CSV_FILENAME = "winequality-red.csv"

RENAME = {
    "fixed acidity": "fixed_acidity",
    "volatile acidity": "volatile_acidity",
    "citric acid": "citric_acid",
    "residual sugar": "residual_sugar",
    "free sulfur dioxide": "free_sulfur_dioxide",
    "total sulfur dioxide": "total_sulfur_dioxide",
    "pH": "ph",
}

KEEP = [
    "fixed_acidity", "volatile_acidity", "citric_acid", "residual_sugar",
    "chlorides", "free_sulfur_dioxide", "total_sulfur_dioxide", "density",
    "ph", "sulphates", "alcohol", "quality"
]
MUST_HAVE = ["quality"]

DB_FILE = Path(__file__).parent / "DATA" / "red_wine.db"
TABLE_NAME = "red_wine"

# ---- The functions ------------------------------------------------------------

def get_kaggle_csv(dataset_handle, filename):
    """Download the dataset via kagglehub and load the CSV into a DataFrame."""
    try:
        dataset_dir = kagglehub.dataset_download(dataset_handle)
        csv_path = Path(dataset_dir) / filename
        return pd.read_csv(csv_path)
    except Exception as error:
        print("Could not get the Kaggle data:", error)
        return None


def tidy_data(df):
    """Rename, keep and clean the columns."""
    df = df.rename(columns=RENAME)
    df = df[KEEP]
    df = df.dropna(subset=MUST_HAVE)
    return df


def save_to_database(df, db_path, table_name):
    """Save the DataFrame into a SQLite database table."""
    db_path.parent.mkdir(exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        df.to_sql(table_name, conn, if_exists="replace", index=False)
    print(f"Saved {len(df)} rows to table '{table_name}' in {db_path}")


if __name__ == "__main__":
    table = get_kaggle_csv(DATASET_HANDLE, CSV_FILENAME)
    if table is not None:
        table = tidy_data(table)
        save_to_database(table, DB_FILE, TABLE_NAME)

def tidy_data(df):
    df = df.rename(columns=RENAME)
    df = df[KEEP]
    df = df.dropna(subset=MUST_HAVE)
    df["quality_tier"] = df["quality"].apply(
        lambda q: "High (7+)" if q >= 7 else ("Average (5-6)" if q >= 5 else "Low (<5)")
    )
    return df
