
-- Project Part III
-- Performance Evaluation

-- Test 1: Query without materialization

EXPLAIN (ANALYZE, BUFFERS)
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
    AND g.state_code = 'NY'
GROUP BY
    g.state_code,
    o.asset_id,
    o.period_year,
    m.measure_code,
    m.measure_label
ORDER BY m.measure_code;


-- Test 2: Query with materialization

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM insurance.state_health_summary
WHERE state_code = 'NY'
ORDER BY measure_code;


-- Test 3: Query with index scans disabled

BEGIN;

SET LOCAL enable_indexscan = off;
SET LOCAL enable_bitmapscan = off;
SET LOCAL enable_indexonlyscan = off;

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM insurance.area_health_observation
WHERE measure_id = (
    SELECT measure_id
    FROM insurance.health_measure
    WHERE measure_code = 'DIABETES_AdjPrev'
)
AND period_year = 2025;

ROLLBACK;


-- Test 4: Query with normal optimizer settings

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM insurance.area_health_observation
WHERE measure_id = (
    SELECT measure_id
    FROM insurance.health_measure
    WHERE measure_code = 'DIABETES_AdjPrev'
)
AND period_year = 2025;

-- Test 5: Selective query without index scans

BEGIN;

SET LOCAL enable_indexscan = off;
SET LOCAL enable_bitmapscan = off;
SET LOCAL enable_indexonlyscan = off;

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM insurance.area_health_observation
WHERE measure_id = (
    SELECT measure_id
    FROM insurance.health_measure
    WHERE measure_code = 'DIABETES_AdjPrev'
)
AND period_year = 2025
AND geo_area_id = (
    SELECT geo_area_id
    FROM insurance.geo_area
    WHERE geography_type = 'County'
    AND geography_code = '36061'
);

ROLLBACK;


-- Test 6: Selective query with normal optimizer settings

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM insurance.area_health_observation
WHERE measure_id = (
    SELECT measure_id
    FROM insurance.health_measure
    WHERE measure_code = 'DIABETES_AdjPrev'
)
AND period_year = 2025
AND geo_area_id = (
    SELECT geo_area_id
    FROM insurance.geo_area
    WHERE geography_type = 'County'
    AND geography_code = '36061'
);