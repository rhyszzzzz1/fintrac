-- FinFlow SMB MySQL import schema
-- Import this into MySQL 8+ / MariaDB-compatible setups.
-- This schema reflects the current backend's live tables and transitional accounting tables.

CREATE DATABASE IF NOT EXISTS finflow_smb
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE finflow_smb;

SET FOREIGN_KEY_CHECKS = 0;

-- ------------------------------------------------------------
-- Core tenant / auth tables
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS companies (
  id VARCHAR(36) PRIMARY KEY,
  legacy_profile_id VARCHAR(36) NULL,
  owner_profile_id VARCHAR(36) NULL,
  legal_name VARCHAR(255) NOT NULL,
  trade_name VARCHAR(255) NULL,
  pan_vat_number VARCHAR(100) NULL,
  registration_number VARCHAR(100) NULL,
  base_currency CHAR(3) NOT NULL DEFAULT 'NPR',
  timezone VARCHAR(64) NOT NULL DEFAULT 'Asia/Kathmandu',
  fiscal_year_start_month TINYINT UNSIGNED NOT NULL DEFAULT 4,
  country_code CHAR(2) NOT NULL DEFAULT 'NP',
  status ENUM('active','suspended','closed') NOT NULL DEFAULT 'active',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_companies_legacy_profile (legacy_profile_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS profiles (
  id VARCHAR(36) PRIMARY KEY,
  name VARCHAR(100) NULL,
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  company_name VARCHAR(255) NULL,
  gst_number VARCHAR(50) NULL,
  address TEXT NULL,
  business_name VARCHAR(255) NULL,
  is_admin TINYINT(1) NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS pending_signups (
  email VARCHAR(255) PRIMARY KEY,
  name VARCHAR(100) NULL,
  password_hash VARCHAR(255) NOT NULL,
  business_name VARCHAR(255) NULL,
  otp_hash VARCHAR(255) NOT NULL,
  otp_expires_at DATETIME NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS kyc_status (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL UNIQUE,
  status ENUM('pending','approved','rejected') NOT NULL DEFAULT 'pending',
  rejection_reason TEXT NULL,
  submitted_at TIMESTAMP NULL DEFAULT NULL,
  reviewed_at TIMESTAMP NULL DEFAULT NULL,
  reviewed_by VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS kyc_documents (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  document_type VARCHAR(100) NOT NULL,
  file_name VARCHAR(255) NOT NULL,
  file_path VARCHAR(500) NOT NULL,
  file_size INT NULL,
  mime_type VARCHAR(100) NULL,
  uploaded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_kyc_documents_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS company_settings (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL UNIQUE,
  company_name VARCHAR(255) NULL,
  gst_number VARCHAR(50) NULL,
  address TEXT NULL,
  currency VARCHAR(10) DEFAULT 'NPR',
  region VARCHAR(50) DEFAULT 'Nepal'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS admin_roles (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL UNIQUE,
  role VARCHAR(50) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS clients (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  linked_profile_id VARCHAR(36) NULL,
  counterparty_id VARCHAR(36) NULL,
  client_name VARCHAR(255) NOT NULL,
  email VARCHAR(255) NULL,
  phone VARCHAR(20) NULL,
  address TEXT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_clients_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS vendors (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  linked_profile_id VARCHAR(36) NULL,
  counterparty_id VARCHAR(36) NULL,
  vendor_name VARCHAR(255) NOT NULL,
  email VARCHAR(255) NULL,
  phone VARCHAR(20) NULL,
  address TEXT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_vendors_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS vendor_products (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  product_name VARCHAR(255) NOT NULL,
  sku VARCHAR(100) NOT NULL,
  category VARCHAR(100) NULL,
  description TEXT NULL,
  selling_price DECIMAL(12,2) NOT NULL,
  tax_rate DECIMAL(5,2) DEFAULT 18,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY unique_vendor_product_sku (user_id, sku)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS inventory (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  linked_vendor_profile_id VARCHAR(36) NULL,
  vendor_product_id VARCHAR(36) NULL,
  linked_purchase_id VARCHAR(36) NULL,
  product_name VARCHAR(255) NOT NULL,
  sku VARCHAR(100) NOT NULL,
  category VARCHAR(100) NULL,
  description TEXT NULL,
  stock_quantity INT NOT NULL DEFAULT 0,
  purchase_price DECIMAL(12,2) NOT NULL,
  selling_price DECIMAL(12,2) NOT NULL,
  tax_rate DECIMAL(5,2) DEFAULT 18,
  vendor_name VARCHAR(255) NULL,
  payment_type ENUM('cash','credit') DEFAULT 'cash',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY unique_sku_per_user (user_id, sku)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS invoices (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  invoice_no VARCHAR(50) NOT NULL,
  client_name VARCHAR(255) NOT NULL,
  amount DECIMAL(14,2) NOT NULL,
  tax_amount DECIMAL(14,2) DEFAULT 0,
  total_amount DECIMAL(14,2) NOT NULL,
  status ENUM('pending','paid','overdue','cancelled') DEFAULT 'pending',
  invoice_date DATE NOT NULL,
  due_date DATE NOT NULL,
  payment_date DATE NULL,
  notes TEXT NULL,
  deleted_at TIMESTAMP NULL DEFAULT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS receivables (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  client_name VARCHAR(255) NOT NULL,
  invoice_id VARCHAR(50) NULL,
  amount DECIMAL(14,2) NOT NULL,
  due_date DATE NOT NULL,
  status ENUM('pending','paid','overdue') DEFAULT 'pending',
  days_overdue INT DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS payables (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  vendor_name VARCHAR(255) NOT NULL,
  invoice_id VARCHAR(50) NULL,
  amount DECIMAL(14,2) NOT NULL,
  due_date DATE NOT NULL,
  status ENUM('pending','paid','overdue') DEFAULT 'pending',
  days_overdue INT DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sales (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  client_name VARCHAR(255) NOT NULL,
  amount DECIMAL(14,2) NOT NULL,
  sale_date DATE NOT NULL,
  notes TEXT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS purchases (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  vendor_name VARCHAR(255) NOT NULL,
  product_name VARCHAR(255) NOT NULL,
  quantity INT NOT NULL DEFAULT 1,
  amount DECIMAL(14,2) NOT NULL,
  purchase_date DATE NOT NULL,
  payment_type ENUM('cash','credit') DEFAULT 'cash',
  payment_status ENUM('paid','pending') DEFAULT 'pending',
  status ENUM('draft','posted','void') NOT NULL DEFAULT 'posted',
  notes TEXT NULL,
  deleted_at TIMESTAMP NULL DEFAULT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Inventory / stock / counterparties
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS items (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NOT NULL,
  name VARCHAR(255) NOT NULL,
  sku VARCHAR(100) NULL,
  description TEXT NULL,
  unit_of_measure VARCHAR(20) DEFAULT 'pcs',
  default_purchase_price DECIMAL(14,2) DEFAULT 0,
  default_selling_price DECIMAL(14,2) DEFAULT 0,
  costing_method_hint ENUM('weighted_average','fifo') NOT NULL DEFAULT 'weighted_average',
  is_active TINYINT(1) DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_item_company_sku (company_id, sku),
  KEY idx_item_company_name (company_id, name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS warehouses (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NOT NULL,
  name VARCHAR(120) NOT NULL,
  code VARCHAR(30) NOT NULL,
  is_default TINYINT(1) DEFAULT 0,
  is_active TINYINT(1) DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_warehouse_company_code (company_id, code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS stock_movements (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NOT NULL,
  item_id VARCHAR(36) NOT NULL,
  warehouse_id VARCHAR(36) NOT NULL,
  movement_type ENUM('opening','purchase_receipt','sale_issue','sales_return','purchase_return','adjustment_in','adjustment_out','transfer_in','transfer_out') NOT NULL,
  quantity_delta DECIMAL(14,4) NOT NULL,
  unit_cost DECIMAL(14,4) DEFAULT NULL,
  total_cost DECIMAL(14,2) DEFAULT NULL,
  reference_type ENUM('opening_balance','purchase_bill','goods_receipt','sales_invoice','sales_credit_note','purchase_debit_note','inventory_adjustment','transfer','manual') NOT NULL,
  reference_id VARCHAR(36) DEFAULT NULL,
  reason VARCHAR(255) DEFAULT NULL,
  cost_layer_ref VARCHAR(36) DEFAULT NULL,
  created_by_user_id VARCHAR(36) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_stock_item_warehouse (company_id, item_id, warehouse_id, created_at),
  KEY idx_stock_reference (company_id, reference_type, reference_id),
  KEY idx_stock_ledger (company_id, item_id, created_at, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS counterparties (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NOT NULL,
  linked_profile_id VARCHAR(36) NULL,
  display_name VARCHAR(255) NOT NULL,
  legal_name VARCHAR(255) NULL,
  tax_number VARCHAR(100) NULL,
  email VARCHAR(255) NULL,
  phone VARCHAR(50) NULL,
  address TEXT NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_counterparties_company_linked_profile (company_id, linked_profile_id),
  KEY idx_counterparties_company_name (company_id, display_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS counterparty_roles (
  id VARCHAR(36) PRIMARY KEY,
  counterparty_id VARCHAR(36) NOT NULL,
  role_type ENUM('customer','vendor') NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_counterparty_roles_pair (counterparty_id, role_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS business_relationships (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NULL,
  buyer_company_id VARCHAR(36) NOT NULL,
  seller_company_id VARCHAR(36) NOT NULL,
  buyer_profile_id VARCHAR(36) NULL,
  seller_profile_id VARCHAR(36) NULL,
  relationship_status ENUM('invited','accepted','rejected','blocked','inactive') NOT NULL DEFAULT 'invited',
  default_payment_terms_days INT NULL,
  default_currency CHAR(3) NOT NULL DEFAULT 'NPR',
  credit_limit DECIMAL(14,2) NULL,
  notes TEXT NULL,
  accepted_at TIMESTAMP NULL DEFAULT NULL,
  responded_by_user_id VARCHAR(36) NULL,
  created_by_user_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_business_relationship_pair (buyer_company_id, seller_company_id),
  KEY idx_business_relationships_company (company_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS fiscal_periods (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NOT NULL,
  period_name VARCHAR(100) NOT NULL,
  start_date DATE NOT NULL,
  end_date DATE NOT NULL,
  status ENUM('open','soft_locked','closed') NOT NULL DEFAULT 'open',
  allow_backdated_posting TINYINT(1) NOT NULL DEFAULT 0,
  closed_at TIMESTAMP NULL DEFAULT NULL,
  closed_by_user_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_fiscal_periods_company_name (company_id, period_name),
  UNIQUE KEY uq_fiscal_periods_company_dates (company_id, start_date, end_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS document_sequences (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NOT NULL,
  fiscal_period_id VARCHAR(36) NULL,
  document_type VARCHAR(64) NOT NULL,
  prefix VARCHAR(64) NOT NULL,
  next_number BIGINT UNSIGNED NOT NULL DEFAULT 1,
  reset_rule ENUM('never','yearly','period') NOT NULL DEFAULT 'yearly',
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_document_sequences_scope (company_id, fiscal_period_id, document_type, prefix)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS chart_of_accounts (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NOT NULL,
  parent_account_id VARCHAR(36) NULL,
  account_code VARCHAR(40) NOT NULL,
  account_name VARCHAR(150) NOT NULL,
  account_type ENUM('asset','liability','equity','income','expense') NOT NULL,
  normal_balance ENUM('debit','credit') NOT NULL,
  is_system TINYINT(1) NOT NULL DEFAULT 0,
  is_control_account TINYINT(1) NOT NULL DEFAULT 0,
  allow_posting TINYINT(1) NOT NULL DEFAULT 1,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_chart_of_accounts_company_code (company_id, account_code),
  UNIQUE KEY uq_chart_of_accounts_company_name (company_id, account_name),
  KEY idx_chart_of_accounts_company_type (company_id, account_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS tax_codes (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NULL,
  user_id VARCHAR(36) NULL,
  code VARCHAR(30) NOT NULL,
  name VARCHAR(100) NOT NULL,
  tax_type ENUM('vat','zero_rated','exempt','non_taxable') NOT NULL DEFAULT 'vat',
  rate_percent DECIMAL(7,4) NOT NULL DEFAULT 0,
  output_tax_account_id VARCHAR(36) NULL,
  input_tax_account_id VARCHAR(36) NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_tax_code_user (user_id, code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS tax_transactions (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NOT NULL,
  tax_code_id VARCHAR(36) NOT NULL,
  source_type ENUM('sales_invoice_line','purchase_bill_line','sales_credit_note_line','purchase_debit_note_line','manual_journal') NOT NULL,
  source_id VARCHAR(36) NOT NULL,
  source_line_id VARCHAR(36) NULL,
  tax_direction ENUM('output','input') NOT NULL,
  counterparty_id VARCHAR(36) NULL,
  counterparty_name VARCHAR(255) NULL,
  document_number VARCHAR(50) NULL,
  transaction_date DATE NOT NULL,
  taxable_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  tax_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  posted_journal_entry_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_tax_transactions_company_date (company_id, transaction_date),
  KEY idx_tax_transactions_tax_code (tax_code_id),
  KEY idx_tax_transactions_source (source_type, source_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS journal_entries (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NULL,
  fiscal_period_id VARCHAR(36) NULL,
  user_id VARCHAR(36) NULL,
  entry_number VARCHAR(80) NULL,
  entry_no VARCHAR(80) NOT NULL,
  entry_date DATE NOT NULL,
  source_type VARCHAR(50) NOT NULL,
  source_id VARCHAR(36) NULL,
  posting_status ENUM('draft','posted','reversed') NOT NULL DEFAULT 'draft',
  status ENUM('posted','reversed') NULL,
  memo VARCHAR(255) NULL,
  created_by_user_id VARCHAR(36) NULL,
  posted_by_user_id VARCHAR(36) NULL,
  posted_at TIMESTAMP NULL DEFAULT NULL,
  reversed_entry_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_journal_entries_company_date (company_id, entry_date),
  KEY idx_journal_entries_source (source_type, source_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS journal_lines (
  id VARCHAR(36) PRIMARY KEY,
  journal_entry_id VARCHAR(36) NOT NULL,
  line_no INT NOT NULL DEFAULT 1,
  line_order INT NULL,
  account_id VARCHAR(36) NULL,
  account_code VARCHAR(40) NULL,
  customer_id VARCHAR(36) NULL,
  vendor_id VARCHAR(36) NULL,
  item_id VARCHAR(36) NULL,
  tax_code_id VARCHAR(36) NULL,
  description VARCHAR(255) NULL,
  debit_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  credit_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  debit DECIMAL(14,2) NULL,
  credit DECIMAL(14,2) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_journal_lines_entry_line (journal_entry_id, line_no),
  KEY idx_journal_lines_account_id (account_id),
  KEY idx_journal_lines_account_code (account_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS audit_logs (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NULL,
  company_id VARCHAR(36) NULL,
  actor_user_id VARCHAR(36) NULL,
  entity_type VARCHAR(100) NULL,
  entity_id VARCHAR(36) NULL,
  action_type VARCHAR(50) NULL,
  action VARCHAR(100) NULL,
  reason VARCHAR(255) NULL,
  before_state JSON NULL,
  after_state JSON NULL,
  ip_address VARCHAR(45) NULL,
  user_agent TEXT NULL,
  http_method VARCHAR(10) NULL,
  method VARCHAR(10) NULL,
  endpoint VARCHAR(255) NULL,
  route VARCHAR(255) NULL,
  status_code INT NULL,
  request_body JSON NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_audit_actor_date (actor_user_id, created_at),
  KEY idx_audit_company_entity (company_id, entity_type, created_at),
  KEY idx_audit_action (action_type, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Cash / settlement
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS bank_accounts (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NOT NULL,
  gl_account_id VARCHAR(36) NULL,
  account_name VARCHAR(150) NOT NULL,
  bank_name VARCHAR(150) NULL,
  account_number VARCHAR(100) NULL,
  branch_name VARCHAR(150) NULL,
  currency_code CHAR(3) NOT NULL DEFAULT 'NPR',
  is_default TINYINT(1) NOT NULL DEFAULT 0,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_bank_accounts_company_number (company_id, account_number)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS payments (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NOT NULL,
  payment_number VARCHAR(50) NULL,
  bank_account_id VARCHAR(36) NULL,
  counterparty_id VARCHAR(36) NULL,
  counterparty_role ENUM('customer','vendor') NULL,
  counterparty_name VARCHAR(255) NULL,
  customer_id VARCHAR(36) NULL,
  vendor_id VARCHAR(36) NULL,
  type ENUM('incoming','outgoing') NOT NULL,
  amount DECIMAL(14,2) NOT NULL,
  allocated_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  unapplied_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  payment_date DATE NOT NULL,
  method ENUM('cash','bank_transfer','cheque','card','wallet','other') DEFAULT 'bank_transfer',
  reference VARCHAR(120) NULL,
  notes TEXT NULL,
  status ENUM('draft','posted','voided') NOT NULL DEFAULT 'posted',
  posted_journal_entry_id VARCHAR(36) NULL,
  created_by_user_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_payment_company_date (company_id, payment_date),
  KEY idx_payment_company_type (company_id, type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS payment_allocations (
  id VARCHAR(36) PRIMARY KEY,
  payment_id VARCHAR(36) NOT NULL,
  invoice_id VARCHAR(36) NULL,
  purchase_id VARCHAR(36) NULL,
  sales_invoice_id VARCHAR(36) NULL,
  purchase_bill_id VARCHAR(36) NULL,
  allocated_amount DECIMAL(14,2) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_alloc_payment (payment_id),
  KEY idx_alloc_invoice (invoice_id),
  KEY idx_alloc_purchase (purchase_id),
  KEY idx_alloc_sales_invoice (sales_invoice_id),
  KEY idx_alloc_purchase_bill (purchase_bill_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Sales / purchasing documents
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS sales_quote_headers (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NULL,
  user_id VARCHAR(36) NULL,
  quote_no VARCHAR(50) NOT NULL,
  business_relationship_id VARCHAR(36) NULL,
  counterparty_id VARCHAR(36) NULL,
  customer_id VARCHAR(36) NULL,
  customer_name VARCHAR(255) NULL,
  customer_legal_name VARCHAR(255) NULL,
  customer_pan_vat_number VARCHAR(100) NULL,
  customer_email VARCHAR(255) NULL,
  customer_phone VARCHAR(50) NULL,
  customer_address TEXT NULL,
  quote_date DATE NOT NULL,
  valid_until DATE NULL,
  status ENUM('draft','sent','accepted','converted','void') NOT NULL DEFAULT 'draft',
  subtotal_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  tax_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  total_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  converted_sales_order_id VARCHAR(36) NULL,
  sequence_id VARCHAR(36) NULL,
  notes TEXT NULL,
  created_by_user_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_sales_quote_headers_company_quote_no (company_id, quote_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sales_quote_lines (
  id VARCHAR(36) PRIMARY KEY,
  sales_quote_id VARCHAR(36) NOT NULL,
  line_no INT NOT NULL,
  item_id VARCHAR(36) NULL,
  description VARCHAR(255) NOT NULL,
  quantity DECIMAL(14,4) NOT NULL DEFAULT 0,
  unit_price DECIMAL(14,4) NOT NULL DEFAULT 0,
  line_total DECIMAL(14,2) NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_sales_quote_lines_header_line (sales_quote_id, line_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sales_order_headers (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NULL,
  user_id VARCHAR(36) NULL,
  order_no VARCHAR(50) NOT NULL,
  sales_quote_id VARCHAR(36) NULL,
  business_relationship_id VARCHAR(36) NULL,
  counterparty_id VARCHAR(36) NULL,
  customer_id VARCHAR(36) NULL,
  customer_name VARCHAR(255) NULL,
  customer_legal_name VARCHAR(255) NULL,
  customer_pan_vat_number VARCHAR(100) NULL,
  customer_email VARCHAR(255) NULL,
  customer_phone VARCHAR(50) NULL,
  customer_address TEXT NULL,
  order_date DATE NOT NULL,
  expected_invoice_date DATE NULL,
  status ENUM('draft','accepted','converted','void') NOT NULL DEFAULT 'draft',
  subtotal_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  total_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  converted_invoice_id VARCHAR(36) NULL,
  sequence_id VARCHAR(36) NULL,
  notes TEXT NULL,
  created_by_user_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_sales_order_headers_company_order_no (company_id, order_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sales_order_lines (
  id VARCHAR(36) PRIMARY KEY,
  sales_order_id VARCHAR(36) NOT NULL,
  sales_quote_line_id VARCHAR(36) NULL,
  line_no INT NOT NULL,
  item_id VARCHAR(36) NULL,
  description VARCHAR(255) NOT NULL,
  ordered_quantity DECIMAL(14,4) NOT NULL DEFAULT 0,
  unit_price DECIMAL(14,4) NOT NULL DEFAULT 0,
  line_total DECIMAL(14,2) NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_sales_order_lines_header_line (sales_order_id, line_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sales_invoice_headers (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NULL,
  user_id VARCHAR(36) NULL,
  invoice_no VARCHAR(50) NOT NULL,
  sales_quote_id VARCHAR(36) NULL,
  sales_order_id VARCHAR(36) NULL,
  business_relationship_id VARCHAR(36) NULL,
  counterparty_id VARCHAR(36) NULL,
  customer_id VARCHAR(36) NULL,
  customer_name VARCHAR(255) NULL,
  customer_legal_name VARCHAR(255) NULL,
  customer_pan_vat_number VARCHAR(100) NULL,
  customer_email VARCHAR(255) NULL,
  customer_phone VARCHAR(50) NULL,
  customer_address TEXT NULL,
  invoice_date DATE NOT NULL,
  due_date DATE NOT NULL,
  status ENUM('draft','approved','posted','partially_paid','paid','overdue','void') NOT NULL DEFAULT 'draft',
  subtotal_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  discount_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  taxable_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  tax_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  total_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  posted_journal_entry_id VARCHAR(36) NULL,
  sequence_id VARCHAR(36) NULL,
  approval_workflow_id VARCHAR(36) NULL,
  approval_status ENUM('not_required','draft','pending_approval','approved','rejected') NOT NULL DEFAULT 'not_required',
  approval_current_step_no INT NULL,
  submitted_by_user_id VARCHAR(36) NULL,
  submitted_at TIMESTAMP NULL DEFAULT NULL,
  approved_by_user_id VARCHAR(36) NULL,
  approved_at TIMESTAMP NULL DEFAULT NULL,
  rejected_by_user_id VARCHAR(36) NULL,
  rejected_at TIMESTAMP NULL DEFAULT NULL,
  rejection_comment TEXT NULL,
  voided_at TIMESTAMP NULL DEFAULT NULL,
  notes TEXT NULL,
  created_by_user_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_sales_invoice_headers_company_invoice_no (company_id, invoice_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sales_invoice_lines (
  id VARCHAR(36) PRIMARY KEY,
  sales_invoice_id VARCHAR(36) NOT NULL,
  line_no INT NOT NULL,
  sales_quote_line_id VARCHAR(36) NULL,
  sales_order_line_id VARCHAR(36) NULL,
  item_id VARCHAR(36) NULL,
  description VARCHAR(255) NOT NULL,
  quantity DECIMAL(14,4) NOT NULL DEFAULT 0,
  unit_price DECIMAL(14,4) NOT NULL DEFAULT 0,
  discount_type ENUM('none','percentage','fixed') NOT NULL DEFAULT 'none',
  discount_value DECIMAL(14,4) NOT NULL DEFAULT 0,
  discount_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  tax_code_id VARCHAR(36) NULL,
  tax_rate DECIMAL(7,4) NOT NULL DEFAULT 0,
  line_subtotal DECIMAL(14,2) NOT NULL DEFAULT 0,
  line_tax_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  line_total DECIMAL(14,2) NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_sales_invoice_lines_header_line (sales_invoice_id, line_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS purchase_order_headers (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NULL,
  user_id VARCHAR(36) NULL,
  order_no VARCHAR(50) NOT NULL,
  business_relationship_id VARCHAR(36) NULL,
  counterparty_id VARCHAR(36) NULL,
  vendor_id VARCHAR(36) NULL,
  vendor_legal_name VARCHAR(255) NULL,
  vendor_pan_vat_number VARCHAR(100) NULL,
  vendor_email VARCHAR(255) NULL,
  vendor_phone VARCHAR(50) NULL,
  vendor_address TEXT NULL,
  expected_date DATE NULL,
  subtotal_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  total_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  sequence_id VARCHAR(36) NULL,
  approved_by_user_id VARCHAR(36) NULL,
  approved_at TIMESTAMP NULL DEFAULT NULL,
  voided_at TIMESTAMP NULL DEFAULT NULL,
  created_by_user_id VARCHAR(36) NULL,
  status ENUM('draft','approved','void') NOT NULL DEFAULT 'draft',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_purchase_order_headers_company_order_no (company_id, order_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS purchase_order_lines (
  id VARCHAR(36) PRIMARY KEY,
  purchase_order_id VARCHAR(36) NOT NULL,
  line_no INT NOT NULL,
  item_id VARCHAR(36) NULL,
  description VARCHAR(255) NOT NULL,
  ordered_quantity DECIMAL(14,4) NOT NULL DEFAULT 0,
  unit_cost DECIMAL(14,4) NOT NULL DEFAULT 0,
  line_total DECIMAL(14,2) NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_purchase_order_lines_header_line (purchase_order_id, line_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS goods_receipt_headers (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NULL,
  user_id VARCHAR(36) NULL,
  receipt_no VARCHAR(50) NOT NULL,
  purchase_order_id VARCHAR(36) NULL,
  business_relationship_id VARCHAR(36) NULL,
  counterparty_id VARCHAR(36) NULL,
  vendor_id VARCHAR(36) NULL,
  vendor_name VARCHAR(255) NULL,
  vendor_legal_name VARCHAR(255) NULL,
  vendor_pan_vat_number VARCHAR(100) NULL,
  vendor_email VARCHAR(255) NULL,
  vendor_phone VARCHAR(50) NULL,
  vendor_address TEXT NULL,
  receipt_date DATE NOT NULL,
  status ENUM('draft','posted','void') NOT NULL DEFAULT 'draft',
  notes TEXT NULL,
  posted_journal_entry_id VARCHAR(36) NULL,
  sequence_id VARCHAR(36) NULL,
  posted_at TIMESTAMP NULL DEFAULT NULL,
  voided_at TIMESTAMP NULL DEFAULT NULL,
  created_by_user_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_goods_receipt_headers_company_receipt_no (company_id, receipt_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS goods_receipt_lines (
  id VARCHAR(36) PRIMARY KEY,
  goods_receipt_id VARCHAR(36) NOT NULL,
  line_no INT NOT NULL,
  purchase_order_line_id VARCHAR(36) NULL,
  item_id VARCHAR(36) NULL,
  description VARCHAR(255) NOT NULL,
  ordered_quantity_snapshot DECIMAL(14,4) NOT NULL DEFAULT 0,
  received_quantity DECIMAL(14,4) NOT NULL DEFAULT 0,
  unit_cost DECIMAL(14,4) NOT NULL DEFAULT 0,
  line_total DECIMAL(14,2) NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_goods_receipt_lines_header_line (goods_receipt_id, line_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS purchase_bill_headers (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NULL,
  user_id VARCHAR(36) NULL,
  bill_no VARCHAR(50) NOT NULL,
  purchase_order_id VARCHAR(36) NULL,
  goods_receipt_id VARCHAR(36) NULL,
  business_relationship_id VARCHAR(36) NULL,
  counterparty_id VARCHAR(36) NULL,
  vendor_id VARCHAR(36) NULL,
  vendor_name VARCHAR(255) NULL,
  vendor_legal_name VARCHAR(255) NULL,
  vendor_pan_vat_number VARCHAR(100) NULL,
  vendor_email VARCHAR(255) NULL,
  vendor_phone VARCHAR(50) NULL,
  vendor_address TEXT NULL,
  bill_date DATE NOT NULL,
  due_date DATE NOT NULL,
  status ENUM('draft','approved','posted','partially_paid','paid','overdue','void') NOT NULL DEFAULT 'draft',
  subtotal_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  discount_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  taxable_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  tax_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  total_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  posted_journal_entry_id VARCHAR(36) NULL,
  sequence_id VARCHAR(36) NULL,
  approval_workflow_id VARCHAR(36) NULL,
  approval_status ENUM('not_required','draft','pending_approval','approved','rejected') NOT NULL DEFAULT 'not_required',
  approval_current_step_no INT NULL,
  submitted_by_user_id VARCHAR(36) NULL,
  submitted_at TIMESTAMP NULL DEFAULT NULL,
  approved_by_user_id VARCHAR(36) NULL,
  approved_at TIMESTAMP NULL DEFAULT NULL,
  rejected_by_user_id VARCHAR(36) NULL,
  rejected_at TIMESTAMP NULL DEFAULT NULL,
  rejection_comment TEXT NULL,
  voided_at TIMESTAMP NULL DEFAULT NULL,
  notes TEXT NULL,
  created_by_user_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_purchase_bill_headers_company_bill_no (company_id, bill_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS purchase_bill_lines (
  id VARCHAR(36) PRIMARY KEY,
  purchase_bill_id VARCHAR(36) NOT NULL,
  line_no INT NOT NULL,
  purchase_order_line_id VARCHAR(36) NULL,
  goods_receipt_line_id VARCHAR(36) NULL,
  item_id VARCHAR(36) NULL,
  description VARCHAR(255) NOT NULL,
  quantity DECIMAL(14,4) NOT NULL DEFAULT 0,
  unit_cost DECIMAL(14,4) NOT NULL DEFAULT 0,
  discount_type ENUM('none','percentage','fixed') NOT NULL DEFAULT 'none',
  discount_value DECIMAL(14,4) NOT NULL DEFAULT 0,
  discount_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  tax_code_id VARCHAR(36) NULL,
  tax_rate DECIMAL(7,4) NOT NULL DEFAULT 0,
  line_subtotal DECIMAL(14,2) NOT NULL DEFAULT 0,
  line_tax_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  line_total DECIMAL(14,2) NOT NULL DEFAULT 0,
  expense_account_id VARCHAR(36) NULL,
  inventory_account_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_purchase_bill_lines_header_line (purchase_bill_id, line_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sales_credit_note_headers (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NULL,
  user_id VARCHAR(36) NULL,
  credit_note_number VARCHAR(50) NOT NULL,
  related_sales_invoice_id VARCHAR(36) NULL,
  business_relationship_id VARCHAR(36) NULL,
  counterparty_id VARCHAR(36) NULL,
  customer_id VARCHAR(36) NULL,
  customer_legal_name VARCHAR(255) NULL,
  customer_pan_vat_number VARCHAR(100) NULL,
  customer_email VARCHAR(255) NULL,
  customer_phone VARCHAR(50) NULL,
  customer_address TEXT NULL,
  credit_note_date DATE NOT NULL,
  status ENUM('draft','approved','posted','void') NOT NULL DEFAULT 'draft',
  subtotal_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  discount_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  taxable_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  tax_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  total_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  posted_journal_entry_id VARCHAR(36) NULL,
  sequence_id VARCHAR(36) NULL,
  approved_by_user_id VARCHAR(36) NULL,
  approved_at TIMESTAMP NULL DEFAULT NULL,
  posted_at TIMESTAMP NULL DEFAULT NULL,
  voided_at TIMESTAMP NULL DEFAULT NULL,
  reason TEXT NULL,
  notes TEXT NULL,
  created_by_user_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_sales_credit_note_headers_company_credit_note_no (company_id, credit_note_number)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sales_credit_note_lines (
  id VARCHAR(36) PRIMARY KEY,
  sales_credit_note_id VARCHAR(36) NOT NULL,
  related_sales_invoice_line_id VARCHAR(36) NULL,
  line_no INT NOT NULL,
  item_id VARCHAR(36) NULL,
  description VARCHAR(255) NOT NULL,
  quantity DECIMAL(14,4) NOT NULL DEFAULT 0,
  unit_price DECIMAL(14,4) NOT NULL DEFAULT 0,
  discount_type ENUM('none','percentage','fixed') NOT NULL DEFAULT 'none',
  discount_value DECIMAL(14,4) NOT NULL DEFAULT 0,
  discount_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  tax_code_id VARCHAR(36) NULL,
  tax_rate DECIMAL(7,4) NOT NULL DEFAULT 0,
  line_subtotal DECIMAL(14,2) NOT NULL DEFAULT 0,
  line_tax_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  line_total DECIMAL(14,2) NOT NULL DEFAULT 0,
  return_to_stock TINYINT(1) NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_sales_credit_note_lines_header_line (sales_credit_note_id, line_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS purchase_debit_note_headers (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NULL,
  user_id VARCHAR(36) NULL,
  debit_note_number VARCHAR(50) NOT NULL,
  related_purchase_bill_id VARCHAR(36) NULL,
  business_relationship_id VARCHAR(36) NULL,
  counterparty_id VARCHAR(36) NULL,
  vendor_id VARCHAR(36) NULL,
  vendor_name VARCHAR(255) NULL,
  vendor_legal_name VARCHAR(255) NULL,
  vendor_pan_vat_number VARCHAR(100) NULL,
  vendor_email VARCHAR(255) NULL,
  vendor_phone VARCHAR(50) NULL,
  vendor_address TEXT NULL,
  debit_note_date DATE NOT NULL,
  status ENUM('draft','approved','posted','void') NOT NULL DEFAULT 'draft',
  subtotal_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  discount_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  taxable_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  tax_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  total_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  posted_journal_entry_id VARCHAR(36) NULL,
  sequence_id VARCHAR(36) NULL,
  approved_by_user_id VARCHAR(36) NULL,
  approved_at TIMESTAMP NULL DEFAULT NULL,
  posted_at TIMESTAMP NULL DEFAULT NULL,
  voided_at TIMESTAMP NULL DEFAULT NULL,
  reason TEXT NULL,
  notes TEXT NULL,
  created_by_user_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_purchase_debit_note_headers_company_debit_note_no (company_id, debit_note_number)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS purchase_debit_note_lines (
  id VARCHAR(36) PRIMARY KEY,
  purchase_debit_note_id VARCHAR(36) NOT NULL,
  related_purchase_bill_line_id VARCHAR(36) NULL,
  line_no INT NOT NULL,
  item_id VARCHAR(36) NULL,
  description VARCHAR(255) NOT NULL,
  quantity DECIMAL(14,4) NOT NULL DEFAULT 0,
  unit_cost DECIMAL(14,4) NOT NULL DEFAULT 0,
  discount_type ENUM('none','percentage','fixed') NOT NULL DEFAULT 'none',
  discount_value DECIMAL(14,4) NOT NULL DEFAULT 0,
  discount_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  tax_code_id VARCHAR(36) NULL,
  tax_rate DECIMAL(7,4) NOT NULL DEFAULT 0,
  line_subtotal DECIMAL(14,2) NOT NULL DEFAULT 0,
  line_tax_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  line_total DECIMAL(14,2) NOT NULL DEFAULT 0,
  expense_account_id VARCHAR(36) NULL,
  inventory_account_id VARCHAR(36) NULL,
  return_to_vendor TINYINT(1) NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_purchase_debit_note_lines_header_line (purchase_debit_note_id, line_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Approval / workflow / other operational tables
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS approval_workflows (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NOT NULL,
  document_type VARCHAR(50) NOT NULL,
  workflow_name VARCHAR(100) NOT NULL,
  require_approval_before_post TINYINT(1) NOT NULL DEFAULT 1,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_by_user_id VARCHAR(36) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS approval_steps (
  id VARCHAR(36) PRIMARY KEY,
  workflow_id VARCHAR(36) NOT NULL,
  step_no INT NOT NULL,
  step_name VARCHAR(100) NOT NULL,
  approver_role VARCHAR(50) NULL,
  min_approvals INT NOT NULL DEFAULT 1,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_approval_steps_workflow_step (workflow_id, step_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS approval_decisions (
  id VARCHAR(36) PRIMARY KEY,
  workflow_id VARCHAR(36) NULL,
  step_id VARCHAR(36) NULL,
  company_id VARCHAR(36) NOT NULL,
  document_type VARCHAR(50) NOT NULL,
  entity_id VARCHAR(36) NOT NULL,
  decision_type ENUM('submitted','approved','rejected','resubmitted') NOT NULL,
  actor_user_id VARCHAR(36) NOT NULL,
  comment TEXT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_approval_decisions_entity (document_type, entity_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS khalti_vendor_payment_sessions (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36) NOT NULL,
  payment_id VARCHAR(36) NULL,
  pidx VARCHAR(100) NOT NULL,
  txn_id VARCHAR(100) NULL,
  amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  status VARCHAR(50) NOT NULL DEFAULT 'initiated',
  raw_request JSON NULL,
  raw_response JSON NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_khalti_vendor_payment_sessions_pidx (pidx)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS = 1;
