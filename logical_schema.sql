
CREATE SCHEMA IF NOT EXISTS insurance;

CREATE TABLE IF NOT EXISTS insurance.customer (
    customer_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    customer_type VARCHAR(30) NOT NULL
);

CREATE TABLE IF NOT EXISTS insurance.account (
    account_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    company_code VARCHAR(30) NOT NULL,
    account_name VARCHAR(150) NOT NULL,
    location_address VARCHAR(255) NOT NULL,
    UNIQUE (company_code, account_name, location_address)
);

CREATE TABLE IF NOT EXISTS insurance.billing_account (
    billing_account_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    billing_address VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS insurance.account_admin (
    admin_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    admin_name VARCHAR(150) NOT NULL
);

CREATE TABLE IF NOT EXISTS insurance.account_member (
    membership_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id BIGINT NOT NULL REFERENCES insurance.account(account_id),
    customer_id BIGINT NOT NULL REFERENCES insurance.customer(customer_id),
    start_date DATE NOT NULL,
    end_date DATE,
    CHECK (end_date IS NULL OR end_date >= start_date),
    UNIQUE (account_id, customer_id, start_date)
);

CREATE TABLE IF NOT EXISTS insurance.account_alias (
    alias_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id BIGINT NOT NULL REFERENCES insurance.account(account_id),
    source_system VARCHAR(100) NOT NULL,
    original_record_id VARCHAR(120),
    original_account_data TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS insurance.associate (
    associate_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    associate_name VARCHAR(150) NOT NULL,
    home_territory_path VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS insurance.writing_number (
    writing_number_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    associate_id BIGINT NOT NULL REFERENCES insurance.associate(associate_id),
    writing_number VARCHAR(80) NOT NULL,
    license_number VARCHAR(100),
    license_state VARCHAR(30),
    license_valid_until DATE,
    UNIQUE (associate_id, writing_number)
);

CREATE TABLE IF NOT EXISTS insurance.manager_contract (
    sit_code_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    writing_number_id BIGINT NOT NULL REFERENCES insurance.writing_number(writing_number_id),
    sit_code VARCHAR(80) NOT NULL,
    is_official_sit_code0 BOOLEAN NOT NULL DEFAULT FALSE,
    production_geo_path VARCHAR(255),
    start_date DATE NOT NULL,
    end_date DATE,
    CHECK (end_date IS NULL OR end_date >= start_date),
    UNIQUE (writing_number_id, sit_code, start_date)
);

CREATE TABLE IF NOT EXISTS insurance.contract (
    contract_number VARCHAR(70) PRIMARY KEY,
    account_id BIGINT NOT NULL REFERENCES insurance.account(account_id),
    issue_date DATE NOT NULL,
    contract_status VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS insurance.contract_benefit (
    benefit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    contract_number VARCHAR(70) NOT NULL REFERENCES insurance.contract(contract_number),
    benefit_type VARCHAR(80) NOT NULL,
    effective_date DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS insurance.contract_premium (
    premium_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    benefit_id BIGINT NOT NULL REFERENCES insurance.contract_benefit(benefit_id),
    premium_amount NUMERIC(14,2) NOT NULL CHECK (premium_amount >= 0),
    effective_date DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS insurance.premium_mgmt_contract (
    assignment_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    premium_id BIGINT NOT NULL REFERENCES insurance.contract_premium(premium_id),
    sit_code_id BIGINT NOT NULL REFERENCES insurance.manager_contract(sit_code_id),
    effective_date DATE NOT NULL,
    end_date DATE,
    writing_role VARCHAR(80) NOT NULL,
    CHECK (end_date IS NULL OR end_date >= effective_date),
    UNIQUE (premium_id, sit_code_id, effective_date, writing_role)
);

CREATE TABLE IF NOT EXISTS insurance.account_billing_use (
    account_id BIGINT NOT NULL REFERENCES insurance.account(account_id),
    billing_account_id BIGINT NOT NULL REFERENCES insurance.billing_account(billing_account_id),
    billing_purpose VARCHAR(60) NOT NULL,
    employee_class VARCHAR(60) NOT NULL,
    PRIMARY KEY (account_id, billing_account_id, billing_purpose, employee_class)
);

CREATE TABLE IF NOT EXISTS insurance.account_admin_role (
    account_id BIGINT NOT NULL REFERENCES insurance.account(account_id),
    admin_id BIGINT NOT NULL REFERENCES insurance.account_admin(admin_id),
    admin_role VARCHAR(80) NOT NULL,
    PRIMARY KEY (account_id, admin_id, admin_role)
);

CREATE TABLE IF NOT EXISTS insurance.account_relation (
    source_account_id BIGINT NOT NULL REFERENCES insurance.account(account_id),
    related_account_id BIGINT NOT NULL REFERENCES insurance.account(account_id),
    relation_type VARCHAR(80) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    PRIMARY KEY (source_account_id, related_account_id, relation_type, start_date),
    CHECK (source_account_id <> related_account_id),
    CHECK (end_date IS NULL OR end_date >= start_date)
);

CREATE TABLE IF NOT EXISTS insurance.account_servicing (
    account_id BIGINT NOT NULL REFERENCES insurance.account(account_id),
    sit_code_id BIGINT NOT NULL REFERENCES insurance.manager_contract(sit_code_id),
    service_role VARCHAR(80) NOT NULL,
    effective_from DATE NOT NULL,
    effective_to DATE,
    PRIMARY KEY (account_id, sit_code_id, service_role, effective_from),
    CHECK (effective_to IS NULL OR effective_to >= effective_from)
);

CREATE TABLE IF NOT EXISTS insurance.associate_relation (
    source_associate_id BIGINT NOT NULL REFERENCES insurance.associate(associate_id),
    related_associate_id BIGINT NOT NULL REFERENCES insurance.associate(associate_id),
    relation_type VARCHAR(80) NOT NULL,
    effective_date DATE NOT NULL,
    PRIMARY KEY (source_associate_id, related_associate_id, relation_type, effective_date),
    CHECK (source_associate_id <> related_associate_id)
);

CREATE TABLE IF NOT EXISTS insurance.manager_contract_upline (
    subordinate_sit_code_id BIGINT NOT NULL REFERENCES insurance.manager_contract(sit_code_id),
    upline_sit_code_id BIGINT NOT NULL REFERENCES insurance.manager_contract(sit_code_id),
    upline_level INTEGER NOT NULL CHECK (upline_level > 0),
    effective_from DATE NOT NULL,
    effective_to DATE,
    PRIMARY KEY (subordinate_sit_code_id, upline_sit_code_id, upline_level, effective_from),
    CHECK (subordinate_sit_code_id <> upline_sit_code_id),
    CHECK (effective_to IS NULL OR effective_to >= effective_from)
);

CREATE TABLE IF NOT EXISTS insurance.customer_relation (
    source_customer_id BIGINT NOT NULL REFERENCES insurance.customer(customer_id),
    related_customer_id BIGINT NOT NULL REFERENCES insurance.customer(customer_id),
    relation_type VARCHAR(80) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    PRIMARY KEY (source_customer_id, related_customer_id, relation_type, start_date),
    CHECK (source_customer_id <> related_customer_id),
    CHECK (end_date IS NULL OR end_date >= start_date)
);

CREATE TABLE IF NOT EXISTS insurance.contract_party_role (
    contract_number VARCHAR(70) NOT NULL REFERENCES insurance.contract(contract_number),
    customer_id BIGINT NOT NULL REFERENCES insurance.customer(customer_id),
    role_type VARCHAR(80) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    PRIMARY KEY (contract_number, customer_id, role_type, start_date),
    CHECK (end_date IS NULL OR end_date >= start_date)
);

CREATE TABLE IF NOT EXISTS insurance.benefit_beneficiary (
    benefit_id BIGINT NOT NULL REFERENCES insurance.contract_benefit(benefit_id),
    customer_id BIGINT NOT NULL REFERENCES insurance.customer(customer_id),
    beneficiary_role VARCHAR(80) NOT NULL,
    benefit_share NUMERIC(6,5) CHECK (benefit_share BETWEEN 0 AND 1),
    PRIMARY KEY (benefit_id, customer_id, beneficiary_role)
);

CREATE TABLE IF NOT EXISTS insurance.commission_inheritance (
    customer_id BIGINT NOT NULL REFERENCES insurance.customer(customer_id),
    associate_id BIGINT NOT NULL REFERENCES insurance.associate(associate_id),
    inheritance_share NUMERIC(6,5) NOT NULL CHECK (inheritance_share > 0 AND inheritance_share <= 1),
    effective_date DATE NOT NULL,
    PRIMARY KEY (customer_id, associate_id, effective_date)
);

CREATE TABLE IF NOT EXISTS insurance.data_source (
    source_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_name VARCHAR(150) NOT NULL UNIQUE,
    organization VARCHAR(150) NOT NULL,
    source_url TEXT NOT NULL,
    license_notes TEXT,
    geography_level VARCHAR(50),
    contains_person_level_data BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS insurance.data_asset (
    asset_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_id BIGINT NOT NULL REFERENCES insurance.data_source(source_id),
    dataset_year INTEGER,
    original_filename VARCHAR(255) NOT NULL,
    object_uri TEXT NOT NULL UNIQUE,
    content_type VARCHAR(100) NOT NULL,
    sha256 CHAR(64),
    acquired_at TIMESTAMPTZ,
    record_count BIGINT,
    quality_status VARCHAR(30) NOT NULL DEFAULT 'pending',
    CHECK (quality_status IN ('pending', 'validated', 'rejected'))
);

CREATE TABLE IF NOT EXISTS insurance.geo_area (
    geo_area_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    geography_type VARCHAR(30) NOT NULL,
    geography_code VARCHAR(20) NOT NULL,
    state_code CHAR(2),
    UNIQUE (geography_type, geography_code)
);

CREATE TABLE IF NOT EXISTS insurance.health_measure (
    measure_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    measure_code VARCHAR(80) NOT NULL UNIQUE,
    measure_label VARCHAR(180) NOT NULL,
    unit VARCHAR(50) NOT NULL,
    value_kind VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS insurance.area_health_observation (
    asset_id BIGINT NOT NULL REFERENCES insurance.data_asset(asset_id),
    geo_area_id BIGINT NOT NULL REFERENCES insurance.geo_area(geo_area_id),
    measure_id BIGINT NOT NULL REFERENCES insurance.health_measure(measure_id),
    period_year INTEGER NOT NULL,
    estimate NUMERIC(12,4),
    lower_ci NUMERIC(12,4),
    upper_ci NUMERIC(12,4),
    PRIMARY KEY (asset_id, geo_area_id, measure_id, period_year),
    CHECK (lower_ci IS NULL OR upper_ci IS NULL OR lower_ci <= upper_ci)
);

CREATE TABLE IF NOT EXISTS insurance.account_geo_crosswalk (
    account_id BIGINT NOT NULL REFERENCES insurance.account(account_id),
    geo_area_id BIGINT NOT NULL REFERENCES insurance.geo_area(geo_area_id),
    evidence_method VARCHAR(60) NOT NULL,
    valid_from DATE NOT NULL,
    valid_to DATE,
    PRIMARY KEY (account_id, geo_area_id, valid_from),
    CHECK (valid_to IS NULL OR valid_to >= valid_from)
);
