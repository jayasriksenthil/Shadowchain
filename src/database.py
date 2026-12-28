"""Step 3: load the CSV files into SQLite."""
import sqlite3
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"

connection = sqlite3.connect(DATA / "shadowchain.db")
try:
    for name in ["bank_vendor", "vendor_provider"]:
        table = pd.read_csv(DATA / f"{name}.csv")
        table.to_sql(name, connection, if_exists="replace", index=False)
        print(f"Saved {len(table)} rows to {name}")
finally:
    connection.close()
