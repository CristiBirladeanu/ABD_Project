# US Zips MongoDB Statistics Project

MongoDB project that performs statistical and geospatial analysis on the SimpleMaps US Zips dataset (~33,000 ZIP codes).

The project uses MongoDB as the database platform and Python (PyMongo) for data import and query execution.

## Technologies

* MongoDB 8
* Docker
* Python 3
* PyMongo

## Dataset

The project uses the free US Zips dataset provided by SimpleMaps:

https://simplemaps.com/data/us-zips

## Project Structure

```text
docker-compose.yml
requirements.txt

src/
├── config.py
├── import_data.py
├── queries.py
└── main.py

simplemaps_uszips_basicv1.94/
└── uszips.csv
```

### Files

* `config.py` – MongoDB connection settings and landmark coordinates
* `import_data.py` – imports the CSV dataset into MongoDB and creates indexes
* `queries.py` – aggregation pipelines for requirements a–f
* `main.py` – command line runner

## Setup

### 1. Start MongoDB

```bash
docker compose up -d
```

### 2. Install dependencies

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

### 3. Import the dataset

```bash
.venv\Scripts\python src\import_data.py
```

## Running Queries

Run any requirement using:

```bash
.venv\Scripts\python src\main.py <requirement>
```

Examples:

```bash
python src\main.py a
python src\main.py e
python src\main.py f
```

Execution statistics can be displayed with:

```bash
python src\main.py a --explain
```

## Implemented Requirements

### a) States with a total population over 10 million

Returns all states whose total population exceeds 10,000,000 inhabitants.

### b) Average city population by state

Calculates the average population of cities for each state.

### c) Largest and smallest city in each state

Determines the cities with the highest and lowest population within every state.

### d) Largest and smallest county in each state

Determines the counties with the highest and lowest population within every state.

### e) Nearest 10 ZIP codes to Willis Tower

Uses geospatial queries to find the 10 ZIP codes closest to the Willis Tower in Chicago.

Coordinates:

```text
41.878876, -87.635918
```

### f) Population between 50 km and 200 km from the Statue of Liberty

Calculates the total population located within the ring defined by:

* minimum distance: 50 km
* maximum distance: 200 km

Coordinates:

```text
40.689247, -74.044502
```

## Indexes

The following indexes are created during import:

* `location_2dsphere`
* `state_id_1`
* `state_id_1_population_-1`

The geospatial index is required for requirements e) and f).

## Notes

* ZIP codes are stored as strings to preserve leading zeros.
* A GeoJSON `location` field is generated during import.
* Aggregation pipelines are implemented using MongoDB Aggregation Framework.
* Geospatial requirements use the `$geoNear` operator.
