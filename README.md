# ShadowChain

Maps bank, vendor and cloud-provider dependencies from public disclosures,
and simulates a provider outage.

## Run

    pip install -r requirements.txt
    python src/scraper.py      # save source pages with Selenium
    python src/extract.py      # find providers with Beautiful Soup
    python src/database.py     # load into SQLite
    python src/main.py AWS     # simulate an outage
    python src/excel.py AWS    # create the Excel report

## Limits

Results cover only the sources listed in `data/bank_vendor.csv`. "Potentially
Affected" means a documented dependency, not a confirmed service failure.
Extracted providers should be checked against the source page.
Some sources announce that a bank has selected a vendor. This does not
prove the system is live yet.
## Author

Jayasri Senthilkumar
