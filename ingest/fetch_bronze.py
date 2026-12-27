import json
from datetime import datetime
from datetime import time
from pathlib import Path
import time

import requests

MAX_PAGES = 5 #keep test runs small; raise later

url = "https://clinicaltrials.gov/api/v2/studies"
params = {"query.cond": "diabetes", "pageSize": 100}

page_token = None
page_number = 1
total = 0

run_folder = Path("data/bronze") / datetime.now().strftime("%Y-%m-%d_%H%M")
                                                           
run_folder.mkdir(parents=True, exist_ok=True)

while True:
    if page_token:
        params["pageToken"] = page_token

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    out_file = run_folder / f"page_{page_number:03d}.json"
    out_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    total += len(data["studies"])

    page_token = data.get("nextPageToken")
    if not page_token or page_number >= MAX_PAGES:
        break

    page_number += 1
    time.sleep(0.5)

print(f"Saved {total} 'studies in {page_number} pages to {run_folder}")