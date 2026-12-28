from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

DATA = Path(__file__).resolve().parent.parent / "data"

for row in pd.read_csv(DATA / "bank_vendor.csv").itertuples():
    file = DATA / "pages" / f"{row.bank}.html"
    if not file.exists():
        print(f"{row.bank}: page not saved yet")
        continue

    soup = BeautifulSoup(file.read_bytes(), "html.parser")
    text = " ".join(soup.get_text(" ").split()).lower()

    found = row.bank.lower() in text and row.vendor.lower() in text
    print(f"{row.bank}: {'names found' if found else 'check manually'}")