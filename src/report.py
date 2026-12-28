import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

connection = sqlite3.connect(ROOT / "data" / "shadowchain.db")
links = pd.read_sql(
    """
    SELECT b.bank AS institution, b.service, b.vendor,
           COALESCE(v.provider, 'Unknown') AS provider,
           v.source_url AS provider_source
    FROM bank_vendor b
    LEFT JOIN vendor_provider v
      ON b.bank = v.bank AND b.vendor = v.vendor AND b.service = v.service
    """,
    connection,
)
connection.close()

summary = links.groupby("provider").size().reset_index(name="potentially_affected_services")

output = ROOT / "reports"
output.mkdir(exist_ok=True)

with pd.ExcelWriter(output / "shadowchain_report.xlsx", engine="openpyxl") as writer:
    summary.to_excel(writer, sheet_name="Provider Impact", index=False)
    links.to_excel(writer, sheet_name="Dependencies", index=False)

print("Report created in the reports folder")