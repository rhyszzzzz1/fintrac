CREATE DATABASE IF NOT EXISTS finflow CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE finflow;

SET FOREIGN_KEY_CHECKS = 0;
DROP VIEW IF EXISTS v_item_stock_balances;
DROP TABLE IF EXISTS
  audit_logs,
  approval_decisions,
  approval_steps,
  approval_workflows,
  bank_accounts,
  business_relationships,
  chart_of_accounts,
  clients,
  company_settings,
  counterparty_roles,
  counterparties,
  document_sequences,
  goods_receipt_lines,
  goods_receipt_headers,
  inventory,
  invoices,
  item_vendor_links,
  items,
  journal_lines,
  journal_entries,
  khalti_vendor_payment_sessions,
  kyc_documents,
  kyc_status,
  payables,
  payment_allocations,
  payments,
  pending_signups,
  profiles,
  purchase_bill_lines,
  purchase_bill_headers,
  purchase_debit_note_lines,
  purchase_debit_note_headers,
  purchase_order_lines,
  purchase_order_headers,
  purchases,
  receivables,
  sales,
  sales_credit_note_lines,
  sales_credit_note_headers,
  sales_invoice_lines,
  sales_invoice_headers,
  sales_order_lines,
  sales_order_headers,
  sales_quote_lines,
  sales_quote_headers,
  stock_movements,
  tax_codes,
  tax_transactions,
  vendor_products,
  vendors,
  warehouses,
  admin_roles;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE profiles (
  id VARCHAR(36) PRIMARY KEY,
  name VARCHAR(100),
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  company_name VARCHAR(255),
  gst_number VARCHAR(50),
  address TEXT,
  business_name VARCHAR(255),
  is_admin TINYINT(1) DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE pending_signups (
  email VARCHAR(255) PRIMARY KEY,
  name VARCHAR(100),
  password_hash VARCHAR(255) NOT NULL,
  business_name VARCHAR(255),
  otp_hash VARCHAR(255) NOT NULL,
  otp_expires_at DATETIME NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE kyc_status (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL UNIQUE,
  status ENUM('pending','approved','rejected') DEFAULT 'pending',
  rejection_reason TEXT,
  submitted_at TIMESTAMP NULL DEFAULT NULL,
  reviewed_at TIMESTAMP NULL DEFAULT NULL,
  reviewed_by VARCHAR(36),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_kyc_status_user FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE kyc_documents (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  document_type VARCHAR(100) NOT NULL,
  file_name VARCHAR(255) NOT NULL,
  file_path VARCHAR(500) NOT NULL,
  file_size INT,
  mime_type VARCHAR(100),
  uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_kyc_doc_user FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE company_settings (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL UNIQUE,
  company_name VARCHAR(255),
  gst_number VARCHAR(50),
  address TEXT,
  currency VARCHAR(10) DEFAULT 'NPR',
  region VARCHAR(50) DEFAULT 'Nepal',
  CONSTRAINT fk_company_settings_user FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE admin_roles (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL UNIQUE,
  role VARCHAR(50) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_admin_role_user FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE warehouses (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  name VARCHAR(255) NOT NULL,
  location TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_warehouse_user FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE vendors (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  linked_profile_id VARCHAR(36),
  vendor_name VARCHAR(255) NOT NULL,
  email VARCHAR(255),
  phone VARCHAR(20),
  address TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_vendor_user FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE vendor_products (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  product_name VARCHAR(255) NOT NULL,
  sku VARCHAR(100) NOT NULL,
  category VARCHAR(100),
  description TEXT,
  selling_price DECIMAL(12,2) NOT NULL,
  tax_rate DECIMAL(5,2) DEFAULT 18,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY unique_vendor_product_sku (user_id, sku),
  CONSTRAINT fk_vendor_prod_user FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE clients (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  linked_profile_id VARCHAR(36),
  client_name VARCHAR(255) NOT NULL,
  email VARCHAR(255),
  phone VARCHAR(20),
  address TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_client_user FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE counterparties (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36),
  display_name VARCHAR(255),
  short_name VARCHAR(100),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE counterparty_roles (
  id VARCHAR(36) PRIMARY KEY,
  counterparty_id VARCHAR(36) NOT NULL,
  role_type VARCHAR(100),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_counterparty_role_counterparty FOREIGN KEY (counterparty_id) REFERENCES counterparties(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE business_relationships (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36),
  counterparty_id VARCHAR(36),
  relationship_type VARCHAR(100),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_br_counterparty FOREIGN KEY (counterparty_id) REFERENCES counterparties(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE items (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  item_name VARCHAR(255) NOT NULL,
  sku VARCHAR(100) NOT NULL,
  description TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_item_user_sku (user_id, sku),
  CONSTRAINT fk_item_user FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE item_vendor_links (
  id VARCHAR(36) PRIMARY KEY,
  item_id VARCHAR(36) NOT NULL,
  vendor_id VARCHAR(36) NOT NULL,
  vendor_sku VARCHAR(100),
  CONSTRAINT fk_ivl_item FOREIGN KEY (item_id) REFERENCES items(id) ON DELETE CASCADE,
  CONSTRAINT fk_ivl_vendor FOREIGN KEY (vendor_id) REFERENCES vendors(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE inventory (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  linked_vendor_profile_id VARCHAR(36),
  vendor_product_id VARCHAR(36),
  linked_purchase_id VARCHAR(36),
  product_name VARCHAR(255) NOT NULL,
  sku VARCHAR(100) NOT NULL,
  category VARCHAR(100),
  description TEXT,
  stock_quantity INT NOT NULL DEFAULT 0,
  purchase_price DECIMAL(12,2) NOT NULL DEFAULT 0,
  selling_price DECIMAL(12,2) NOT NULL DEFAULT 0,
  tax_rate DECIMAL(5,2) DEFAULT 18,
  vendor_name VARCHAR(255),
  payment_type ENUM('cash','credit') DEFAULT 'cash',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY unique_sku_per_user (user_id, sku),
  CONSTRAINT fk_inventory_user FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE stock_movements (
  id VARCHAR(36) PRIMARY KEY,
  item_id VARCHAR(36) NULL,
  warehouse_id VARCHAR(36) NULL,
  user_id VARCHAR(36) NULL,
  movement_type VARCHAR(50) NULL,
  quantity INT NOT NULL DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_sm_item FOREIGN KEY (item_id) REFERENCES items(id) ON DELETE SET NULL,
  CONSTRAINT fk_sm_warehouse FOREIGN KEY (warehouse_id) REFERENCES warehouses(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE OR REPLACE VIEW v_item_stock_balances AS
SELECT
  item_id,
  warehouse_id,
  SUM(quantity) AS quantity
FROM stock_movements
GROUP BY item_id, warehouse_id;

CREATE TABLE purchases (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  vendor_name VARCHAR(255) NOT NULL,
  product_name VARCHAR(255) NOT NULL,
  quantity INT NOT NULL DEFAULT 1,
  amount DECIMAL(14,2) NOT NULL,
  purchase_date DATE NOT NULL,
  payment_type ENUM('cash','credit') DEFAULT 'cash',
  payment_status ENUM('paid','pending') DEFAULT 'pending',
  notes TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE invoices (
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
  notes TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE receivables (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  linked_invoice_id VARCHAR(36),
  client_name VARCHAR(255) NOT NULL,
  amount DECIMAL(14,2) NOT NULL,
  due_date DATE NOT NULL,
  status ENUM('pending','paid','overdue') DEFAULT 'pending',
  days_overdue INT DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE payables (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  vendor_name VARCHAR(255) NOT NULL,
  linked_purchase_id VARCHAR(36),
  amount DECIMAL(14,2) NOT NULL,
  due_date DATE NOT NULL,
  status ENUM('pending','paid','overdue') DEFAULT 'pending',
  days_overdue INT DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE sales (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  client_name VARCHAR(255) NOT NULL,
  amount DECIMAL(14,2) NOT NULL,
  sale_date DATE NOT NULL,
  notes TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE sales_quote_headers (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  quote_no VARCHAR(50),
  client_name VARCHAR(255),
  total_amount DECIMAL(14,2),
  status VARCHAR(50),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE sales_quote_lines (
  id VARCHAR(36) PRIMARY KEY,
  sales_quote_id VARCHAR(36) NOT NULL,
  item_id VARCHAR(36),
  description TEXT,
  qty INT DEFAULT 1,
  unit_price DECIMAL(14,2),
  line_order INT DEFAULT 0,
  CONSTRAINT fk_quote_header FOREIGN KEY (sales_quote_id) REFERENCES sales_quote_headers(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE sales_order_headers (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  order_no VARCHAR(50),
  client_name VARCHAR(255),
  total_amount DECIMAL(14,2),
  status VARCHAR(50),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE sales_order_lines (
  id VARCHAR(36) PRIMARY KEY,
  sales_order_id VARCHAR(36) NOT NULL,
  item_id VARCHAR(36),
  description TEXT,
  qty INT DEFAULT 1,
  unit_price DECIMAL(14,2),
  line_order INT DEFAULT 0,
  CONSTRAINT fk_order_header FOREIGN KEY (sales_order_id) REFERENCES sales_order_headers(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE sales_invoice_headers (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  invoice_no VARCHAR(50),
  client_name VARCHAR(255),
  total_amount DECIMAL(14,2),
  status VARCHAR(50),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE sales_invoice_lines (
  id VARCHAR(36) PRIMARY KEY,
  sales_invoice_id VARCHAR(36) NOT NULL,
  item_id VARCHAR(36),
  description TEXT,
  qty INT DEFAULT 1,
  unit_price DECIMAL(14,2),
  line_order INT DEFAULT 0,
  CONSTRAINT fk_invoice_header FOREIGN KEY (sales_invoice_id) REFERENCES sales_invoice_headers(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE purchase_order_headers (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  order_no VARCHAR(50),
  vendor_name VARCHAR(255),
  total_amount DECIMAL(14,2),
  status VARCHAR(50),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE purchase_order_lines (
  id VARCHAR(36) PRIMARY KEY,
  purchase_order_id VARCHAR(36) NOT NULL,
  item_id VARCHAR(36),
  description TEXT,
  qty INT DEFAULT 1,
  unit_price DECIMAL(14,2),
  line_order INT DEFAULT 0,
  CONSTRAINT fk_po_header FOREIGN KEY (purchase_order_id) REFERENCES purchase_order_headers(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE purchase_bill_headers (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  bill_no VARCHAR(50),
  vendor_name VARCHAR(255),
  total_amount DECIMAL(14,2),
  status VARCHAR(50),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE purchase_bill_lines (
  id VARCHAR(36) PRIMARY KEY,
  purchase_bill_id VARCHAR(36) NOT NULL,
  item_id VARCHAR(36),
  description TEXT,
  qty INT DEFAULT 1,
  unit_price DECIMAL(14,2),
  line_order INT DEFAULT 0,
  CONSTRAINT fk_pb_header FOREIGN KEY (purchase_bill_id) REFERENCES purchase_bill_headers(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE purchase_debit_note_headers (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  note_no VARCHAR(50),
  vendor_name VARCHAR(255),
  total_amount DECIMAL(14,2),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE purchase_debit_note_lines (
  id VARCHAR(36) PRIMARY KEY,
  purchase_debit_note_id VARCHAR(36) NOT NULL,
  item_id VARCHAR(36),
  description TEXT,
  qty INT DEFAULT 1,
  unit_price DECIMAL(14,2),
  CONSTRAINT fk_pdn_header FOREIGN KEY (purchase_debit_note_id) REFERENCES purchase_debit_note_headers(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE goods_receipt_headers (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  receipt_no VARCHAR(50),
  vendor_name VARCHAR(255),
  total_amount DECIMAL(14,2),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE goods_receipt_lines (
  id VARCHAR(36) PRIMARY KEY,
  goods_receipt_id VARCHAR(36) NOT NULL,
  item_id VARCHAR(36),
  qty INT DEFAULT 1,
  unit_price DECIMAL(14,2),
  CONSTRAINT fk_gr_header FOREIGN KEY (goods_receipt_id) REFERENCES goods_receipt_headers(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE chart_of_accounts (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36),
  account_name VARCHAR(255),
  account_code VARCHAR(50),
  account_type VARCHAR(50),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE journal_entries (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36),
  narration TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE journal_lines (
  id VARCHAR(36) PRIMARY KEY,
  journal_entry_id VARCHAR(36) NOT NULL,
  account_id VARCHAR(36),
  debit DECIMAL(14,2) DEFAULT 0,
  credit DECIMAL(14,2) DEFAULT 0,
  CONSTRAINT fk_jl_entry FOREIGN KEY (journal_entry_id) REFERENCES journal_entries(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE tax_codes (
  id VARCHAR(36) PRIMARY KEY,
  code VARCHAR(50),
  description VARCHAR(255),
  rate DECIMAL(5,2)
) ENGINE=InnoDB;

CREATE TABLE tax_transactions (
  id VARCHAR(36) PRIMARY KEY,
  invoice_id VARCHAR(36),
  tax_code_id VARCHAR(36),
  amount DECIMAL(14,2),
  CONSTRAINT fk_tax_tx_taxcode FOREIGN KEY (tax_code_id) REFERENCES tax_codes(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE payments (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36),
  payment_date DATE,
  amount DECIMAL(14,2),
  method VARCHAR(50),
  reference VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE payment_allocations (
  id VARCHAR(36) PRIMARY KEY,
  payment_id VARCHAR(36) NOT NULL,
  target_type VARCHAR(100),
  target_id VARCHAR(36),
  amount DECIMAL(14,2),
  CONSTRAINT fk_pa_payment FOREIGN KEY (payment_id) REFERENCES payments(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE khalti_vendor_payment_sessions (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36),
  payload JSON,
  status VARCHAR(50),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE bank_accounts (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36),
  bank_name VARCHAR(255),
  account_no VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE document_sequences (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36),
  name VARCHAR(255),
  last_value BIGINT DEFAULT 0
) ENGINE=InnoDB;

CREATE TABLE approval_workflows (
  id VARCHAR(36) PRIMARY KEY,
  company_id VARCHAR(36),
  name VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE approval_steps (
  id VARCHAR(36) PRIMARY KEY,
  workflow_id VARCHAR(36) NOT NULL,
  step_order INT DEFAULT 0,
  role VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_ap_step_workflow FOREIGN KEY (workflow_id) REFERENCES approval_workflows(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE approval_decisions (
  id VARCHAR(36) PRIMARY KEY,
  workflow_id VARCHAR(36),
  entity_id VARCHAR(36),
  decision VARCHAR(50),
  actor_user_id VARCHAR(36),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE audit_logs (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NULL,
  http_method VARCHAR(10) NOT NULL,
  endpoint VARCHAR(255) NOT NULL,
  status_code INT NOT NULL,
  request_body JSON NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_audit_user FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE SET NULL,
  KEY idx_audit_user_date (user_id, created_at)
) ENGINE=InnoDB;

CREATE INDEX idx_profiles_email ON profiles(email);
CREATE INDEX idx_inventory_user_sku ON inventory(user_id, sku);
CREATE INDEX idx_vendor_user ON vendors(user_id);
