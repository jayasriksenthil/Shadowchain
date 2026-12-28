"""Step 1: open each source page in Chrome and save it."""
import sys
import time
from pathlib import Path

import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

DATA = Path(__file__).resolve().parent.parent / "data"
PAGES = DATA / "pages"


def main():
    PAGES.mkdir(parents=True, exist_ok=True)
    refresh = "--refresh" in sys.argv
    driver = webdriver.Chrome()
    try:
        for row in pd.read_csv(DATA / "bank_vendor.csv").itertuples():
            file = PAGES / f"{row.bank}.html"
            if file.exists() and not refresh:
                print(f"{row.bank}: already saved")
                continue
            try:
                driver.get(row.source_url)
                WebDriverWait(driver, 30).until(
                    EC.presence_of_element_located((By.TAG_NAME, "p")))
                if row.bank.split()[0].lower() not in driver.page_source.lower():
                    print(f"{row.bank}: unexpected page, not saved")
                    continue
                file.write_text(driver.page_source, encoding="utf-8")
                print(f"{row.bank}: saved")
            except Exception as error:
                print(f"{row.bank}: failed ({type(error).__name__})")
            time.sleep(3)  # pause between requests
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
