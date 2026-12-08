-- Unity Catalog Zero-Trust Dynamic Column Masking & Row-Level Security UDFs

-- 1. Dynamic Column Masking for International Bank Account Numbers (IBAN)
CREATE OR REPLACE FUNCTION prod_risk_catalog.security.mask_iban(iban STRING)
RETURN CASE
  WHEN is_account_group_member('credit_risk_officers') THEN iban
  ELSE CONCAT('XX', REPEAT('*', LENGTH(iban) - 6), RIGHT(iban, 4))
END;

ALTER TABLE prod_risk_catalog.silver.conformed_credit_facilities
ALTER COLUMN counterparty_iban SET MASK prod_risk_catalog.security.mask_iban;

-- 2. Dynamic Column Masking for National Tax Identifiers
CREATE OR REPLACE FUNCTION prod_risk_catalog.security.mask_tax_id(tax_id STRING)
RETURN CASE
  WHEN is_account_group_member('compliance_audit_team') THEN tax_id
  ELSE SHA2(CONCAT(tax_id, 'SECURITY_SALT_2026'), 256)
END;

-- 3. Dynamic Row-Level Security for Jurisdictional Portfolio Isolation
CREATE OR REPLACE FUNCTION prod_risk_catalog.security.jurisdiction_rls(region_code STRING)
RETURN is_account_group_member('global_risk_executives')
  OR is_account_group_member(CONCAT('risk_analyst_', LOWER(region_code)));

ALTER TABLE prod_risk_catalog.gold.ifrs9_provisions
SET ROW FILTER prod_risk_catalog.security.jurisdiction_rls ON (region_code);
