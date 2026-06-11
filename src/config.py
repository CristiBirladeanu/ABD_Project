import os
from pathlib import Path

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = "uszips"
COLLECTION_NAME = "zips"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "simplemaps_uszips_basicv1.94" / "uszips.csv"

WILLIS_TOWER = [-87.635918, 41.878876]
STATUE_OF_LIBERTY = [-74.044502, 40.689247]
