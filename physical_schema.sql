
-- Project Part III
-- Physical Database Design

-- 1. Regular Indexes

CREATE INDEX IF NOT EXISTS idx_contract_account_status
ON insurance.contract (account_id, contract_status);

CREATE INDEX IF NOT EXISTS idx_contract_benefit_contract
ON insurance.contract_benefit (contract_number);

CREATE INDEX IF NOT EXISTS idx_contract_premium_benefit_date
ON insurance.contract_premium (benefit_id, effective_date);

CREATE INDEX IF NOT EXISTS idx_account_member_customer
ON insurance.account_member (customer_id);

CREATE INDEX IF NOT EXISTS idx_contract_party_customer
ON insurance.contract_party_role (customer_id);

CREATE INDEX IF NOT EXISTS idx_account_geo_area
ON insurance.account_geo_crosswalk (geo_area_id);

CREATE INDEX IF NOT EXISTS idx_health_observation_measure_year
ON insurance.area_health_observation
(measure_id, period_year, geo_area_id);


-- 2. Partial Indexes

CREATE INDEX IF NOT EXISTS idx_account_member_open
ON insurance.account_member (account_id, customer_id)
WHERE end_date IS NULL;

CREATE INDEX IF NOT EXISTS idx_contract_party_open
ON insurance.contract_party_role (customer_id, contract_number)
WHERE end_date IS NULL;

CREATE INDEX IF NOT EXISTS idx_account_geo_open
ON insurance.account_geo_crosswalk (account_id, geo_area_id)
WHERE valid_to IS NULL;


-- 3. Update Statistics

ANALYZE insurance.contract;
ANALYZE insurance.contract_benefit;
ANALYZE insurance.contract_premium;
ANALYZE insurance.account_member;
ANALYZE insurance.contract_party_role;
ANALYZE insurance.account_geo_crosswalk;
ANALYZE insurance.area_health_observation;
