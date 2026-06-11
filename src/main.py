import argparse
import json

from pymongo import MongoClient

from config import COLLECTION_NAME, DB_NAME, MONGO_URI
from queries import PIPELINES


def run(requirement, explain=False):
    pipeline, title = PIPELINES[requirement]
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client[DB_NAME]

    print(f"=== Requirement {requirement}) {title} ===")
    if explain:
        stats = db.command(
            "explain",
            {"aggregate": COLLECTION_NAME, "pipeline": pipeline, "cursor": {}},
            verbosity="executionStats",
        )
        exec_stats = find_key(stats, "executionStats") or {}
        summary = {
            "winning_stage": describe_stage(find_key(stats, "winningPlan")),
            "execution": {
                "nReturned": exec_stats.get("nReturned"),
                "executionTimeMillis": exec_stats.get("executionTimeMillis"),
                "totalKeysExamined": exec_stats.get("totalKeysExamined"),
                "totalDocsExamined": exec_stats.get("totalDocsExamined"),
            },
        }
        print(json.dumps(summary, indent=2))
    else:
        for doc in db[COLLECTION_NAME].aggregate(pipeline):
            print(json.dumps(doc, ensure_ascii=False))


def describe_stage(plan):
    stages = []
    while isinstance(plan, dict):
        stage = plan.get("stage")
        if stage:
            stages.append(stage + (f" ({plan['indexName']})" if "indexName" in plan else ""))
        plan = plan.get("inputStage") or plan.get("queryPlan")
    return " <- ".join(stages) or "n/a"


def find_key(obj, key):
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for value in obj.values():
            found = find_key(value, key)
            if found is not None:
                return found
    elif isinstance(obj, list):
        for item in obj:
            found = find_key(item, key)
            if found is not None:
                return found
    return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="US Zips MongoDB requirements")
    parser.add_argument("requirement", choices=sorted(PIPELINES), help="which requirement to run")
    parser.add_argument("--explain", action="store_true", help="show executionStats instead of results")
    args = parser.parse_args()
    run(args.requirement, explain=args.explain)
