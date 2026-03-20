from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import csv

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

# ✅ Your provided URL
driver.get("https://job-boards.greenhouse.io/remotecom")

time.sleep(7)

# ✅ Scroll to load all jobs
for _ in range(5):
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)

# ✅ Correct selector for Greenhouse jobs
jobs = driver.find_elements(By.CSS_SELECTOR, "a[href*='/jobs/']")

links = []

for job in jobs:
    url = job.get_attribute("href")
    if url:
        links.append(url)

driver.quit()

# ✅ Remove duplicates
links = list(set(links))

# ✅ Save file
with open("../data/raw/job_links.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["url"])
    for link in links:
        writer.writerow([link])

print(f"{len(links)} Job links saved!")