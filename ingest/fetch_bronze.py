import json
from datetime import date
from pathlib import Path

import requests

url = "https://clinicaltrials.gov/api/v2/studies"
params = {"query.cond": "diabetes", "pageSize": 100}

response = requests.get(url, params=params, timeout = 30)
response.raise_for_status()
data = response.json()

run_folder = Path("data/bronze") / date.today().isoformat()
run_folder.mkdir(parents=True, exist_ok=True)

out_file = run_folder / "page_001.json"
out_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

print(f"Saved {len(data['studies'])} studies to {out_file}")