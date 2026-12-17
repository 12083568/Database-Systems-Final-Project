CREATE TABLE IF NOT EXISTS insurance.pipeline_run (
    run_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,
    data_checksum VARCHAR(64) NOT NULL,
    completed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    prediction_count INTEGER NOT NULL,
    status VARCHAR(20) NOT NULL
);
