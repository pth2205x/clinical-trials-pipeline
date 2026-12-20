import requests
import json


url = "https://clinicaltrials.gov/api/v2/studies"
params = {"pageSize": 1}

response = requests.get(url, params=params, timeout=30)
response.raise_for_status

data = response.json()
#print(json.dumps(data, indent=2))

#print(data.keys())
#print(data["studies"][0].keys())
#print(data["studies"][0]["protocolSection"].keys())

proto = data["studies"][0]["protocolSection"]
#print(proto["statusModule"].keys())
#print(proto["conditionsModule"].keys())
print("Status:", proto["statusModule"]["overallStatus"])
for condition in proto["conditionsModule"]["conditions"]:
    print(condition)