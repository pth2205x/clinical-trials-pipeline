import json
import sys

with open(sys.argv[1], encoding="utf-8") as f:
    data = json.load(f)

with open("data/sample_study.json", "w", encoding="utf-8") as f:
    json.dump(data["studies"][0], f, indent=2, ensure_ascii=False)