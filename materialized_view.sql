
-- Project Part III
-- Selective Materialization

CREATE MATERIALIZED VIEW IF NOT EXISTS
insurance.state_health_summary AS

SELECT
    g.state_code,
    o.asset_id,
    o.period_year,
    m.measure_code,
    m.measure_label,
    COUNT(DISTINCT g.geo_area_id) AS county_count,
    ROUND(AVG(o.estimate)::numeric, 2) AS avg_prevalence,
    MIN(o.estimate) AS min_prevalence,
    MAX(o.estimate) AS max_prevalence
FROM insurance.area_health_observation o
JOIN insurance.geo_area g
    ON o.geo_area_id = g.geo_area_id
JOIN insurance.health_measure m
    ON o.measure_id = m.measure_id
WHERE g.geography_type = 'County'
GROUP BY
    g.state_code,
    o.asset_id,
    o.period_year,
    m.measure_code,
    m.measure_label;

-- Index for the materialized view

CREATE UNIQUE INDEX IF NOT EXISTS idx_state_health_summary
ON insurance.state_health_summary
(state_code, asset_id, period_year, measure_code);

-- Update statistics

ANALYZE insurance.state_health_summary;

-- Refresh materialized results

REFRESH MATERIALIZED VIEW
insurance.state_health_summary;
