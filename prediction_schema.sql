
-- Project Part III
-- Machine Learning Results Integration

CREATE TABLE IF NOT EXISTS
insurance.county_health_prediction (
    prediction_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    geo_area_id BIGINT NOT NULL
        REFERENCES insurance.geo_area(geo_area_id),

    period_year INTEGER NOT NULL,

    model_name VARCHAR(50) NOT NULL,

    actual_prevalence DOUBLE PRECISION NOT NULL
        CHECK (actual_prevalence BETWEEN 0 AND 100),

    predicted_prevalence DOUBLE PRECISION NOT NULL
        CHECK (predicted_prevalence BETWEEN 0 AND 100),

    UNIQUE (geo_area_id, period_year, model_name)
);

CREATE INDEX IF NOT EXISTS idx_prediction_model_year
ON insurance.county_health_prediction
(model_name, period_year);
