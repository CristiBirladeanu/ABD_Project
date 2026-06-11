from config import STATUE_OF_LIBERTY, WILLIS_TOWER

# a) States with a total population over 10 million.
PIPELINE_A = [
    {"$group": {"_id": "$state_id", "total_population": {"$sum": "$population"}}},
    {"$match": {"total_population": {"$gt": 10_000_000}}},
    {"$sort": {"total_population": -1}},
    {"$project": {"_id": 0, "state": "$_id", "total_population": 1}},
]

# b) Average city population by state.
PIPELINE_B = [
    {
        "$group": {
            "_id": {"state": "$state_id", "city": "$city"},
            "city_population": {"$sum": "$population"},
        }
    },
    {"$group": {"_id": "$_id.state", "avg_city_population": {"$avg": "$city_population"}}},
    {"$sort": {"_id": 1}},
    {"$project": {"_id": 0, "state": "$_id", "avg_city_population": {"$round": ["$avg_city_population", 0]}}},
]

# c) Largest and smallest city (by population) in each state.
PIPELINE_C = [
    {
        "$group": {
            "_id": {"state": "$state_id", "city": "$city"},
            "city_population": {"$sum": "$population"},
        }
    },
    {"$sort": {"_id.state": 1, "city_population": -1}},
    {
        "$group": {
            "_id": "$_id.state",
            "largest_city": {"$first": {"name": "$_id.city", "population": "$city_population"}},
            "smallest_city": {"$last": {"name": "$_id.city", "population": "$city_population"}},
        }
    },
    {"$sort": {"_id": 1}},
    {"$project": {"_id": 0, "state": "$_id", "largest_city": 1, "smallest_city": 1}},
]

# d) Largest and smallest county (by population) in each state.
PIPELINE_D = [
    {
        "$group": {
            "_id": {"state": "$state_id", "fips": "$county_fips"},
            "county_name": {"$first": "$county_name"},
            "county_population": {"$sum": "$population"},
        }
    },
    {"$sort": {"_id.state": 1, "county_population": -1}},
    {
        "$group": {
            "_id": "$_id.state",
            "largest_county": {"$first": {"name": "$county_name", "population": "$county_population"}},
            "smallest_county": {"$last": {"name": "$county_name", "population": "$county_population"}},
        }
    },
    {"$sort": {"_id": 1}},
    {"$project": {"_id": 0, "state": "$_id", "largest_county": 1, "smallest_county": 1}},
]

# e) The 10 zips nearest to the Willis Tower, Chicago.
PIPELINE_E = [
    {
        "$geoNear": {
            "near": {"type": "Point", "coordinates": WILLIS_TOWER},
            "distanceField": "distance_m",
            "spherical": True,
        }
    },
    {"$limit": 10},
    {
        "$project": {
            "_id": 0,
            "zip": 1,
            "city": 1,
            "state_id": 1,
            "population": 1,
            "distance_km": {"$round": [{"$divide": ["$distance_m", 1000]}, 2]},
        }
    },
]

# f) Total population between 50 and 200 km around the Statue of Liberty.
PIPELINE_F = [
    {
        "$geoNear": {
            "near": {"type": "Point", "coordinates": STATUE_OF_LIBERTY},
            "distanceField": "distance_m",
            "minDistance": 50_000,
            "maxDistance": 200_000,
            "spherical": True,
        }
    },
    {
        "$group": {
            "_id": None,
            "total_population": {"$sum": "$population"},
            "zip_count": {"$sum": 1},
        }
    },
    {"$project": {"_id": 0, "total_population": 1, "zip_count": 1}},
]

PIPELINES = {
    "a": (PIPELINE_A, "States with a total population over 10 million"),
    "b": (PIPELINE_B, "Average city population by state"),
    "c": (PIPELINE_C, "Largest and smallest city in each state"),
    "d": (PIPELINE_D, "Largest and smallest county in each state"),
    "e": (PIPELINE_E, "Nearest 10 zips to the Willis Tower"),
    "f": (PIPELINE_F, "Total population 50-200 km around the Statue of Liberty"),
}
