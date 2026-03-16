import json
import pandas as pd

def load_spider(filepath):
    with open(filepath, encoding="utf-8") as f:
        data = json.load(f)
    records = []
    for item in data:
        records.append({
            "question": item["question"],
            "sql": item["query"],
            "db_id": item["db_id"]
        })
    return pd.DataFrame(records)

# Load Spider dataset
spider_train = load_spider("data/spider/train_spider.json")
spider_dev   = load_spider("data/spider/dev.json")

print("Spider Train samples:", len(spider_train))
print("Spider Dev samples:", len(spider_dev))

# Save as CSV
spider_train.to_csv("data/spider_train.csv", index=False)
spider_dev.to_csv("data/spider_dev.csv", index=False)

print("Files saved successfully!")
print("\nSample data:")
print(spider_train.head(3))
