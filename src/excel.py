"""Step 5: write the Excel report."""
import sys
from pathlib import Path

import pandas as pd
from openpyxl.styles import Font, PatternFill

from main import load_tables, simulate_outage

REPORTS = Path(__file__).resolve().parent.parent / "reports"


def main():
    banks, providers = load_tables()
    third = banks.rename(columns={"vendor": "provider_entity"})
    third = third.assign(parent_entity=third["bank"], level="Third-party")
    fourth = providers.rename(columns={"vendor": "parent_entity",
                                       "provider": "provider_entity"})
    fourth = fourth.assign(level="Fourth-party")
    columns = ["bank", "parent_entity", "provider_entity", "level",
               "service", "year", "source_url", "confidence"]
    links = pd.concat([third[columns], fourth[columns]],
                      ignore_index=True).drop_duplicates()

    summary = (links.groupby("provider_entity")
               .agg(relationship_count=("bank", "size"),
                    dependent_banks=("bank", "nunique"))
               .reset_index()
               .sort_values("dependent_banks", ascending=False))
    outage = simulate_outage(" ".join(sys.argv[1:]) or "AWS")

    REPORTS.mkdir(exist_ok=True)
    output = REPORTS / "shadowchain_report.xlsx"
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        summary.to_excel(writer, sheet_name="Provider Summary", index=False)
        links.to_excel(writer, sheet_name="Relationships", index=False)
        outage.to_excel(writer, sheet_name="Outage Simulation", index=False)
        for sheet in writer.sheets.values():
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            for cell in sheet[1]:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="17365D")
            for column in sheet.columns:
                width = max(len(str(cell.value or "")) for cell in column)
                sheet.column_dimensions[column[0].column_letter].width = min(width + 3, 50)
    print("Report saved:", output)


if __name__ == "__main__":
    main()
