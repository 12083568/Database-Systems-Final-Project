
import csv
import hashlib
from pathlib import Path

base = Path(__file__).resolve().parent
csv_path = base / "Data lake" / "raw" / "cdc_places_2025.csv"
output_path = base / "import_health_data.sql"

measures = {
    "DIABETES": "Diabetes",
    "OBESITY": "Obesity",
    "CSMOKING": "Current smoking",
    "LPA": "Physical inactivity",
    "SLEEP": "Short sleep duration"
}

def quote(value):
    return "'" + str(value).replace("'", "''") + "'"

def number(value):
    return str(float(value)) if value.strip() else "NULL"

with csv_path.open(encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

checksum = hashlib.sha256(csv_path.read_bytes()).hexdigest()

sql = ["BEGIN;"]

# Register data source
sql.append("""
INSERT INTO insurance.data_source
(source_name, organization, source_url, geography_level)
VALUES
('CDC PLACES', 'CDC',
 'https://data.cdc.gov/d/i46a-9kgh', 'County')
ON CONFLICT (source_name) DO NOTHING;
""")

# Register data asset
sql.append(f"""
INSERT INTO insurance.data_asset
(source_id, dataset_year, original_filename,
 object_uri, content_type, sha256,
 record_count, quality_status)
SELECT source_id, 2025, 'cdc_places_2025.csv',
       'supabase://insurance-health-lake/raw/cdc_places_2025.csv',
       'text/csv', '{checksum}', {len(rows)}, 'validated'
FROM insurance.data_source
WHERE source_name = 'CDC PLACES'
ON CONFLICT (object_uri)
DO UPDATE SET
    sha256 = EXCLUDED.sha256,
    record_count = EXCLUDED.record_count,
    quality_status = EXCLUDED.quality_status;
""")

# Register health measures
for code, label in measures.items():
    sql.append(f"""
INSERT INTO insurance.health_measure
(measure_code, measure_label, unit, value_kind)
VALUES
('{code}_AdjPrev', '{label}',
 'percent', 'age_adjusted_prevalence')
ON CONFLICT (measure_code) DO NOTHING;
""")

# Insert geographic areas
geo_values = []

for row in rows:
    fips = row["CountyFIPS"].zfill(5)
    state = row["StateAbbr"]

    geo_values.append(
        f"('County', {quote(fips)}, {quote(state)})"
    )

sql.append("""
INSERT INTO insurance.geo_area
(geography_type, geography_code, state_code)
VALUES
""" + ",\n".join(geo_values) + """
ON CONFLICT (geography_type, geography_code)
DO NOTHING;
""")

# Prepare health observations
observations = []
counts = {code: 0 for code in measures}

for row in rows:
    fips = row["CountyFIPS"].zfill(5)

    for code in measures:
        estimate = row[f"{code}_AdjPrev"].strip()

        if not estimate:
            continue

        ci = row[f"{code}_Adj95CI"].strip()
        lower = "NULL"
        upper = "NULL"

        if ci:
            bounds = ci.strip("()").split(",")
            if len(bounds) == 2:
                lower = number(bounds[0])
                upper = number(bounds[1])

        observations.append(
            f"({quote(fips)}, "
            f"'{code}_AdjPrev', "
            f"{number(estimate)}, {lower}, {upper})"
        )

        counts[code] += 1

# Insert observations in batches
batch_size = 1000

for i in range(0, len(observations), batch_size):
    batch = observations[i:i + batch_size]

    sql.append("""
INSERT INTO insurance.area_health_observation
(asset_id, geo_area_id, measure_id,
 period_year, estimate, lower_ci, upper_ci)
SELECT a.asset_id, g.geo_area_id, m.measure_id,
       2025, v.estimate, v.lower_ci, v.upper_ci
FROM (VALUES
""" + ",\n".join(batch) + """
) AS v(fips, measure_code, estimate, lower_ci, upper_ci)
JOIN insurance.geo_area g
    ON g.geography_code = v.fips
    AND g.geography_type = 'County'
JOIN insurance.health_measure m
    ON m.measure_code = v.measure_code
CROSS JOIN insurance.data_asset a
WHERE a.object_uri =
    'supabase://insurance-health-lake/raw/cdc_places_2025.csv'
ON CONFLICT
(asset_id, geo_area_id, measure_id, period_year)
DO UPDATE SET
    estimate = EXCLUDED.estimate,
    lower_ci = EXCLUDED.lower_ci,
    upper_ci = EXCLUDED.upper_ci;
""")

sql.append("ANALYZE insurance.geo_area;")
sql.append("ANALYZE insurance.health_measure;")
sql.append("ANALYZE insurance.area_health_observation;")
sql.append("COMMIT;")

output_path.write_text("\n".join(sql), encoding="utf-8")

print("SQL file generated successfully.")
print("Num of geographic areas:", len(geo_values))

for code, count in counts.items():
    print(measures[code] + ":", count)

print("Total observations:", len(observations))
