"""Step 2: read saved pages and find the cloud provider."""
import re
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

DATA = Path(__file__).resolve().parent.parent / "data"
PROVIDERS = {
    "AWS": r"\bAWS\b|Amazon Web Services",
    "Microsoft Azure": r"\bAzure\b",
    "Google Cloud": r"Google Cloud",
}
COLUMNS = ["bank", "vendor", "service", "provider",
           "year", "source_url", "confidence"]


def find_providers(html):
    soup = BeautifulSoup(html, "html.parser")
    parts = soup.find_all(["title", "h1", "p", "li"])
    text = " ".join(part.get_text(" ") for part in parts)
    return [name for name, pattern in PROVIDERS.items()
            if re.search(pattern, text, re.IGNORECASE)]


def main():
    rows = []
    for row in pd.read_csv(DATA / "bank_vendor.csv").itertuples():
        file = DATA / "pages" / f"{row.bank}.html"
        if not file.exists():
            print(f"{row.bank}: page not saved yet")
            continue
        found = find_providers(file.read_bytes())
        print(f"{row.bank}: {', '.join(found) or 'no provider found'}")
        status = "auto-extracted" if len(found) == 1 else "check manually"
        for provider in found:
            rows.append([row.bank, row.vendor, row.service, provider,
                         row.year, row.source_url, status])
    pd.DataFrame(rows, columns=COLUMNS).to_csv(
        DATA / "vendor_provider.csv", index=False)


if __name__ == "__main__":
    main()
