# School district offices, whole nation, one file per school year

Every public school district in the United States, with its office address, county and map point (latitude and longitude).

- **Source:** NCES EDGE "School District Office Locations" (Public LEA geocodes), built from the Common Core of Data. U.S. government work, public domain.
- **Service:** `https://nces.ed.gov/opengis/rest/services/K12_School_Locations/EDGE_GEOCODE_PUBLICLEA_<YYZZ>/MapServer/0`
- **Files:** `2024-25.csv`, `2025-26.csv`, and so on. Columns, when NCES has them: LEAID, NAME, state codes, STREET, CITY, ZIP, CNTY (county FIPS), NMCNTY (county name), LAT, LON, LOCALE, SCHOOLYEAR.
- **How it updates:** the "Fetch school districts" GitHub Action checks on the 1st of each month. When NCES publishes a new school year, it opens a pull request with the new file. Old years stay as they are, so you can compare years.
- **By hand:** `python3 tools/fetch_school_districts.py` (newest year) or `--year 2425`.

Use: find every school board that can tax a county (match CNTY to the county's 5-digit FIPS), and place school district office stars on a map without geocoding each address.

Note: the map point is the **office**, not the district's boundary. Boundaries are a separate NCES file.
