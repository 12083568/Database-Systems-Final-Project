import hashlib
import subprocess
import sys
import time
import os
from pathlib import Path

from sqlalchemy import text
from database import engine

BASE = Path(__file__).resolve().parent
RAW = BASE / "Data lake" / "raw"

SOURCE_FILES = [
    RAW / "cdc_places_2025.csv",
    RAW / "cdc_svi_2022.csv"
]


def calculate_checksum():
    digest = hashlib.sha256()

    for path in SOURCE_FILES:
        digest.update(path.name.encode())
        digest.update(path.read_bytes())

    return digest.hexdigest()


def run_script(filename):
    subprocess.run(
        [sys.executable, str(BASE / filename)],
        cwd=BASE,
        check=True,
        env={**os.environ, "MPLBACKEND": "Agg"}
    )


def execute_sql(conn, filename):
    sql = (BASE / filename).read_text()

    # Use the outer SQLAlchemy transaction.
    sql = sql.replace("BEGIN;", "")
    sql = sql.replace("COMMIT;", "")

    conn.exec_driver_sql(sql)


def run_pipeline(force=False):

    checksum = calculate_checksum()

    with engine.begin() as conn:
        execute_sql(conn, "pipeline_schema.sql")

        previous = conn.execute(text("""
            SELECT data_checksum
            FROM insurance.pipeline_run
            WHERE status = 'SUCCESS'
            ORDER BY run_id DESC
            LIMIT 1
        """)).scalar()

    print("Current checksum:", checksum)

    if previous == checksum and not force:
        print("No data changes detected.")
        print("Retraining skipped.")
        return

    print("New data version detected.")

    print("\nStep 1: Prepare health observations")
    run_script("import_health_data.py")

    print("\nStep 2: Retrain ML models")
    run_script("train_model.py")

    print("\nStep 3: Prepare prediction results")
    run_script("import_predictions.py")

    if calculate_checksum() != checksum:
        raise RuntimeError(
            "Source files changed during training. "
            "Please run the pipeline again."
        )

    print("\nStep 4: Update PostgreSQL")

    with engine.begin() as conn:

        execute_sql(conn, "import_health_data.sql")

        conn.execute(text("""
            DELETE FROM insurance.county_health_prediction
            WHERE period_year = 2025
            AND model_name IN (
                'Linear Regression', 'Random Forest'
            )
        """))

        execute_sql(conn, "import_predictions.sql")

        print("\nStep 5: Refresh materialized view")

        conn.execute(text("""
            REFRESH MATERIALIZED VIEW
            insurance.state_health_summary
        """))

        count = conn.execute(text("""
            SELECT COUNT(*)
            FROM insurance.county_health_prediction
            WHERE period_year = 2025
            AND model_name IN (
                'Linear Regression', 'Random Forest'
            )
        """)).scalar()

        conn.execute(text("""
            INSERT INTO insurance.pipeline_run
            (data_checksum, prediction_count, status)
            VALUES (:checksum, :count, 'SUCCESS')
        """), {
            "checksum": checksum,
            "count": count
        })

    print("\nPipeline completed successfully.")
    print("Total prediction records:", count)


if __name__ == "__main__":

    if "--watch" in sys.argv:
        print("Automatic data monitoring started.")

        while True:
            try:
                run_pipeline()
            except Exception as exc:
                print("Pipeline failed:", type(exc).__name__)

            print("Next data check in 60 seconds.")
            time.sleep(60)

    else:
        run_pipeline(force="--force" in sys.argv)
