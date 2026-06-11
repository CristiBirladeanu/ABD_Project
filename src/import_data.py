import csv
import json
import sys

from pymongo import ASCENDING, DESCENDING, GEOSPHERE, MongoClient

from config import COLLECTION_NAME, CSV_PATH, DB_NAME, MONGO_URI

BATCH_SIZE = 5000


def transform(row):
    lat = float(row["lat"]) if row["lat"] else None
    lng = float(row["lng"]) if row["lng"] else None
    doc = {
        "zip": row["zip"],
        "lat": lat,
        "lng": lng,
        "city": row["city"],
        "state_id": row["state_id"],
        "state_name": row["state_name"],
        "zcta": row["zcta"].upper() == "TRUE",
        "parent_zcta": row["parent_zcta"] or None,
        "population": int(row["population"]) if row["population"] else None,
        "density": float(row["density"]) if row["density"] else None,
        "county_fips": row["county_fips"],
        "county_name": row["county_name"],
        "county_weights": json.loads(row["county_weights"]) if row["county_weights"] else {},
        "county_names_all": row["county_names_all"].split("|") if row["county_names_all"] else [],
        "county_fips_all": row["county_fips_all"].split("|") if row["county_fips_all"] else [],
        "imprecise": row["imprecise"].upper() == "TRUE",
        "military": row["military"].upper() == "TRUE",
        "timezone": row["timezone"],
    }
    if lat is not None and lng is not None:
        doc["location"] = {"type": "Point", "coordinates": [lng, lat]}
    return doc


def main():
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    try:
        client.admin.command("ping")
    except Exception as exc:
        sys.exit(f"Cannot reach MongoDB at {MONGO_URI}: {exc}\nIs the container running? (docker compose up -d)")

    coll = client[DB_NAME][COLLECTION_NAME]
    coll.drop()

    inserted = 0
    batch = []
    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            batch.append(transform(row))
            if len(batch) >= BATCH_SIZE:
                coll.insert_many(batch)
                inserted += len(batch)
                batch = []
    if batch:
        coll.insert_many(batch)
        inserted += len(batch)
    print(f"Inserted {inserted} documents into {DB_NAME}.{COLLECTION_NAME}")

    coll.create_index([("location", GEOSPHERE)], name="location_2dsphere")
    coll.create_index([("state_id", ASCENDING)], name="state_id_1")
    coll.create_index([("state_id", ASCENDING), ("population", DESCENDING)], name="state_id_1_population_-1")
    print("Indexes:")
    for name in coll.index_information():
        print(f"  - {name}")


if __name__ == "__main__":
    main()
