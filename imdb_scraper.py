from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import json
import pandas as pd
import time
from datetime import datetime

# ---------------- DRIVER SETUP ----------------
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

wait = WebDriverWait(driver, 30)

# ---------------- OPEN IMDb ----------------
driver.get("https://www.imdb.com/chart/top/")
time.sleep(5)

# Accept cookies if needed
try:
    wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//button[contains(.,'Accept')]"))
    ).click()
except:
    pass

# ---------------- EXTRACT JSON DATA ----------------
script_tag = wait.until(
    EC.presence_of_element_located(
        (By.XPATH, "//script[@type='application/ld+json']")
    )
)

data = json.loads(script_tag.get_attribute("innerHTML"))
movies = data["itemListElement"]

rows = []
for rank, item in enumerate(movies, start=1):
    movie = item["item"]
    rows.append({
        "Scrape_Date": datetime.now().strftime("%Y-%m-%d"),
        "Rank": rank,
        "Title": movie["name"],
        "IMDb_Rating": movie["aggregateRating"]["ratingValue"],
        "Votes": movie["aggregateRating"]["ratingCount"],
        "Movie_URL": movie["url"]
    })

# ---------------- SAVE CSV ----------------
df = pd.DataFrame(rows)
df.to_csv("output/imdb_top_250.csv", index=False)

print("✅ Data scraped successfully")

driver.quit()
