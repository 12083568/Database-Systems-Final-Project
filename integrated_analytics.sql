-- Project Part III
-- Integrated Health Analytics

SELECT
    g.geography_code AS county_fips,
    g.state_code,
    p.period_year,
    p.model_name,
    o.estimate AS observed_prevalence,
    ROUND(p.predicted_prevalence::numeric, 2)
        AS predicted_prevalence,
    ROUND(ABS(
        o.estimate - p.predicted_prevalence
    )::numeric, 2) AS prediction_error
FROM insurance.county_health_prediction p
JOIN insurance.geo_area g
    ON p.geo_area_id = g.geo_area_id
JOIN insurance.area_health_observation o
    ON p.geo_area_id = o.geo_area_id
    AND p.period_year = o.period_year
JOIN insurance.health_measure m
    ON o.measure_id = m.measure_id
JOIN insurance.data_asset a
    ON o.asset_id = a.asset_id
WHERE m.measure_code = 'DIABETES_AdjPrev'
    AND a.object_uri =
        'supabase://insurance-health-lake/raw/cdc_places_2025.csv'
    AND p.model_name = 'Linear Regression'
ORDER BY o.estimate DESC
LIMIT 10;