
import csv
import math
from pathlib import Path

base = Path(__file__).resolve().parent

csv_path = base / "results" / "model_predictions.csv"
output_path = base / "import_predictions.sql"

models = [
    "Linear Regression",
    "Random Forest"
]

with csv_path.open(encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

values = []

for row in rows:
    fips = row["CountyFIPS"].zfill(5)
    actual = float(row["DIABETES_AdjPrev"])

    for model in models:
        predicted = float(row[model])

        if not (
            math.isfinite(actual)
            and math.isfinite(predicted)
            and 0 <= actual <= 100
            and 0 <= predicted <= 100
        ):
            raise ValueError(
                f"Invalid prediction for {fips}"
            )

        values.append(
            f"('{fips}', 2025, '{model}', "
            f"{actual}, {predicted})"
        )

sql = """
BEGIN;

INSERT INTO insurance.county_health_prediction
(geo_area_id, period_year, model_name,
 actual_prevalence, predicted_prevalence)

SELECT
    g.geo_area_id,
    v.period_year,
    v.model_name,
    v.actual,
    v.predicted
FROM (VALUES
""" + ",\n".join(values) + """
) AS v(fips, period_year, model_name, actual, predicted)

JOIN insurance.geo_area g
    ON g.geography_code = v.fips
    AND g.geography_type = 'County'

ON CONFLICT (geo_area_id, period_year, model_name)
DO UPDATE SET
    actual_prevalence = EXCLUDED.actual_prevalence,
    predicted_prevalence = EXCLUDED.predicted_prevalence;

ANALYZE insurance.county_health_prediction;

COMMIT;
"""

output_path.write_text(sql, encoding="utf-8")

print("SQL file generated successfully.")
print("Num of testing counties:", len(rows))
print("Num of models:", len(models))
print("Num of predictions:", len(values))
