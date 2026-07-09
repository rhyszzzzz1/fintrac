import { createRequire } from "module";
import { fileURLToPath } from "url";

const require = createRequire(import.meta.url);

const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const { ChartOfAccountsService, DEFAULT_ACCOUNT_CODES } = require("../finflow-backend/services/chartOfAccountsService");

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const ROOT_ENV = path.join(__dirname, "../.env");

const DRY_RUN = process.argv.includes("--dry-run");
const SHARED_PASSWORD = "admin123";
const SHARED_PASSWORD_HASH = "$2a$10$rOHLKZXN6QXH1KeQd4LPVOLWqhWJxFhq.dpXvU4SHcQqXPY8p5cQy";
const COMPANY_NAME = "FinFlow Demo Trading Pvt. Ltd.";
const TRADE_NAME = "FinFlow Demo";

const newId = () => crypto.randomUUID();
const money = (value) => Number(Number(value || 0).toFixed(2));
const qty = (value) => Number(Number(value || 0).toFixed(4));

function loadEnvFile(filePath) {
  if (!fs.existsSync(filePath)) return;
  const contents = fs.readFileSync(filePath, "utf8");
  for (const rawLine of contents.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line || line.startsWith("#") || !line.includes("=")) continue;
    const index = line.indexOf("=");
    const key = line.slice(0, index).trim();
    let value = line.slice(index + 1).trim();
    if ((value.startsWith('"') && value.endsWith('"')) || (value.startsWith("'") && value.endsWith("'"))) {
      value = value.slice(1, -1);
    }
    if (key && process.env[key] === undefined) {
      process.env[key] = value;
    }
  }
}

const ACCOUNTS = [
  { name: "Asha Sharma", email: "asha.sharma@finflow.local", title: "Owner / Director" },
  { name: "Bikash Thapa", email: "bikash.thapa@finflow.local", title: "Finance Manager" },
  { name: "Chitra Gurung", email: "chitra.gurung@finflow.local", title: "Sales Executive" },
  { name: "Dipak K.C.", email: "dipak.kc@finflow.local", title: "Procurement Officer" },
  { name: "Elena Tamang", email: "elena.tamang@finflow.local", title: "Warehouse Supervisor" },
  { name: "Firoz Ansari", email: "firoz.ansari@finflow.local", title: "Operations Lead" },
  { name: "Gita Maharjan", email: "gita.maharjan@finflow.local", title: "Accountant" },
  { name: "Hari Pradhan", email: "hari.pradhan@finflow.local", title: "Branch Manager" },
  { name: "Indira Basnet", email: "indira.basnet@finflow.local", title: "Internal Auditor" },
  { name: "Jeevan Rai", email: "jeevan.rai@finflow.local", title: "Customer Support" },
];

const CUSTOMERS = [
  { displayName: "Corner Store Pokhara", legalName: "Corner Store Pokhara Pvt. Ltd.", email: "orders@cornerstore.example" },
  { displayName: "Hotel Annapurna Supplies", legalName: "Hotel Annapurna Supplies Pvt. Ltd.", email: "procurement@annapurna.example" },
  { displayName: "Lalitpur Retail Mart", legalName: "Lalitpur Retail Mart Pvt. Ltd.", email: "buying@lalitpurretail.example" },
];

const VENDORS = [
  { displayName: "National Wholesale Depot", legalName: "National Wholesale Depot Pvt. Ltd.", email: "orders@nwd.example" },
  { displayName: "City Import House", legalName: "City Import House Pvt. Ltd.", email: "imports@cih.example" },
  { displayName: "Terai Agro Distributors", legalName: "Terai Agro Distributors Pvt. Ltd.", email: "sales@teraiagro.example" },
];

const PRODUCTS = [
  { name: "Organic Basmati Rice 25kg", sku: "DEMO-GRAIN-01", category: "Food", purchase: 3200, sell: 3890, openingQty: 220 },
  { name: "Cold-Pressed Mustard Oil 1L", sku: "DEMO-OIL-01", category: "Food", purchase: 285, sell: 350, openingQty: 380 },
  { name: "Whole Milk Powder 500g", sku: "DEMO-DAIRY-01", category: "Food", purchase: 420, sell: 495, openingQty: 310 },
  { name: "LED Bulb 12W (pack of 4)", sku: "DEMO-ELEC-01", category: "Electrical", purchase: 680, sell: 899, openingQty: 260 },
  { name: "Stainless Steel Cookware Set", sku: "DEMO-KIT-01", category: "Kitchen", purchase: 4500, sell: 5490, openingQty: 95 },
  { name: "Notebook A4 Ruled (10pc)", sku: "DEMO-STA-01", category: "Stationery", purchase: 320, sell: 450, openingQty: 500 },
  { name: "Cotton T-Shirt Unisex L", sku: "DEMO-APP-01", category: "Apparel", purchase: 450, sell: 790, openingQty: 400 },
  { name: "Galvanized Roofing Sheet", sku: "DEMO-BLD-01", category: "Building", purchase: 920, sell: 1150, openingQty: 180 },
  { name: "Fertilizer NPK 25kg", sku: "DEMO-AGR-01", category: "Agriculture", purchase: 2800, sell: 3250, openingQty: 150 },
  { name: "Dishwasher Liquid 2L", sku: "DEMO-HHM-01", category: "Household", purchase: 195, sell: 275, openingQty: 340 },
  { name: "Aluminium Laptop Stand", sku: "DEMO-ACC-01", category: "Electronics", purchase: 1200, sell: 1790, openingQty: 175 },
  { name: "Wooden Office Chair", sku: "DEMO-FUR-01", category: "Furniture", purchase: 8500, sell: 11200, openingQty: 72 },
];

const DEMO_WAREHOUSES = [
  { name: "Main Warehouse", code: "MAIN" },
  { name: "Retail Floor", code: "RETAIL" },
];

function isMissingTableError(err) {
  return err && (err.code === "ER_NO_SUCH_TABLE" || err.errno === 1146);
}

async function countRows(conn, table) {
  const [rows] = await conn.execute(`SELECT COUNT(*) AS count FROM ${table}`);
  return Number(rows[0]?.count || 0);
}

async function getDefaults(pool, companyId) {
  const service = new ChartOfAccountsService(pool);
  return service.getCompanyDefaultAccounts(companyId);
}

async function ensureIdAndPassword(conn, account, passwordHash) {
  const profileId = newId();
  await conn.execute(
    `INSERT INTO profiles (id, name, email, password_hash, company_name, business_name, address)
     VALUES (?, ?, ?, ?, ?, ?, ?)
     ON DUPLICATE KEY UPDATE
       name = VALUES(name),
       company_name = VALUES(company_name),
       business_name = VALUES(business_name),
       address = VALUES(address)`,
    [profileId, account.name, account.email, passwordHash, COMPANY_NAME, TRADE_NAME, "Demo business address, Kathmandu, Nepal"]
  );

  await conn.execute(
    `INSERT INTO kyc_status (id, user_id, status, submitted_at, reviewed_at)
     VALUES (?, ?, 'approved', NOW(), NOW())
     ON DUPLICATE KEY UPDATE status = 'approved', reviewed_at = NOW(), updated_at = NOW()`,
    [newId(), profileId]
  );

  await conn.execute(
    `INSERT INTO company_settings (id, user_id, company_name, gst_number, address, currency, region)
     VALUES (?, ?, ?, ?, ?, 'NPR', 'Nepal')
     ON DUPLICATE KEY UPDATE company_name = VALUES(company_name), gst_number = VALUES(gst_number), address = VALUES(address)`,
    [newId(), profileId, COMPANY_NAME, `PAN-${profileId.slice(0, 8).toUpperCase()}`, "Demo company billing address"]
  );

  if (account.title === "Owner / Director") {
    await conn.execute(
      `INSERT INTO admin_roles (id, user_id, role)
       VALUES (?, ?, 'admin')
       ON DUPLICATE KEY UPDATE role = VALUES(role)`,
      [newId(), profileId]
    );
  }

  return profileId;
}

async function seedCounterparties(conn, companyId, ownerProfileId, rows, roleType) {
  const seeded = [];
  for (const row of rows) {
    const counterpartyId = newId();
    await conn.execute(
      `INSERT INTO counterparties (id, company_id, linked_profile_id, display_name, legal_name, tax_number, email, phone, address, is_active)
       VALUES (?, ?, NULL, ?, ?, ?, ?, ?, ?, 1)
       ON DUPLICATE KEY UPDATE
         display_name = VALUES(display_name),
         legal_name = VALUES(legal_name),
         email = VALUES(email),
         phone = VALUES(phone),
         address = VALUES(address),
         is_active = 1`,
      [counterpartyId, companyId, row.displayName, row.legalName, `TAX-${counterpartyId.slice(0, 8).toUpperCase()}`, row.email, null, `${row.displayName}, Nepal`]
    );

    await conn.execute(
      `INSERT INTO counterparty_roles (id, counterparty_id, role_type)
       VALUES (?, ?, ?)
       ON DUPLICATE KEY UPDATE role_type = VALUES(role_type)`,
      [newId(), counterpartyId, roleType]
    );

    if (roleType === "customer") {
      await conn.execute(
        `INSERT INTO clients (id, user_id, linked_profile_id, counterparty_id, client_name, email, phone, address)
         VALUES (?, ?, NULL, ?, ?, ?, ?, ?)
         ON DUPLICATE KEY UPDATE client_name = VALUES(client_name), email = VALUES(email), phone = VALUES(phone), address = VALUES(address)`,
        [newId(), ownerProfileId, counterpartyId, row.displayName, row.email, null, `${row.displayName}, Nepal`]
      );
    } else {
      await conn.execute(
        `INSERT INTO vendors (id, user_id, linked_profile_id, counterparty_id, vendor_name, email, phone, address)
         VALUES (?, ?, NULL, ?, ?, ?, ?, ?)
         ON DUPLICATE KEY UPDATE vendor_name = VALUES(vendor_name), email = VALUES(email), phone = VALUES(phone), address = VALUES(address)`,
        [newId(), ownerProfileId, counterpartyId, row.displayName, row.email, null, `${row.displayName}, Nepal`]
      );
    }

    seeded.push({
      id: counterpartyId,
      display_name: row.displayName,
      legal_name: row.legalName,
      email: row.email,
      role_type: roleType,
    });
  }

  return seeded;
}

async function seedInventory(conn, companyId, ownerProfileId, defaultAccounts, taxRate = 13) {
  const warehouseIds = [];
  for (const warehouse of DEMO_WAREHOUSES) {
    const id = newId();
    warehouseIds.push(id);
    await conn.execute(
      `INSERT INTO warehouses (id, company_id, name, code, is_default, is_active)
       VALUES (?, ?, ?, ?, ?, 1)
       ON DUPLICATE KEY UPDATE name = VALUES(name), is_default = VALUES(is_default), is_active = 1`,
      [id, companyId, warehouse.name, warehouse.code, warehouse.code === "MAIN" ? 1 : 0]
    );
  }

  for (let index = 0; index < PRODUCTS.length; index += 1) {
    const product = PRODUCTS[index];
    const itemId = newId();
    const warehouseId = warehouseIds[index % warehouseIds.length];
    const openingCost = money(product.purchase);

    await conn.execute(
      `INSERT INTO items (id, company_id, name, sku, description, unit_of_measure, default_purchase_price, default_selling_price, costing_method_hint, is_active)
       VALUES (?, ?, ?, ?, ?, 'pcs', ?, ?, 'weighted_average', 1)
       ON DUPLICATE KEY UPDATE name = VALUES(name), description = VALUES(description), default_purchase_price = VALUES(default_purchase_price), default_selling_price = VALUES(default_selling_price), is_active = 1`,
      [itemId, companyId, product.name, product.sku, `${product.category} demo item`, openingCost, money(product.sell)]
    );

    await conn.execute(
      `INSERT INTO stock_movements (id, company_id, item_id, warehouse_id, movement_type, quantity_delta, unit_cost, total_cost, reference_type, reference_id, reason, cost_layer_ref, created_by_user_id)
       VALUES (?, ?, ?, ?, 'opening', ?, ?, ?, 'opening_balance', ?, ?, ?, ?)`,
      [newId(), companyId, itemId, warehouseId, qty(product.openingQty), openingCost, money(product.openingQty * openingCost), newId(), 'Opening stock seed', newId(), ownerProfileId]
    );

    await conn.execute(
      `INSERT INTO inventory (id, user_id, linked_vendor_profile_id, vendor_product_id, linked_purchase_id, product_name, sku, category, description, stock_quantity, purchase_price, selling_price, tax_rate, vendor_name, payment_type, created_at, updated_at)
       VALUES (?, ?, NULL, NULL, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'credit', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
       ON DUPLICATE KEY UPDATE stock_quantity = VALUES(stock_quantity), purchase_price = VALUES(purchase_price), selling_price = VALUES(selling_price), category = VALUES(category), description = VALUES(description), vendor_name = VALUES(vendor_name), tax_rate = VALUES(tax_rate)`,
      [newId(), ownerProfileId, product.name, product.sku, product.category, `${product.category} demo item`, Math.trunc(product.openingQty), money(product.purchase), money(product.sell), taxRate, 'National Wholesale Depot']
    );

    await conn.execute(
      `INSERT INTO vendor_products (id, user_id, product_name, sku, category, description, selling_price, tax_rate)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?)
       ON DUPLICATE KEY UPDATE selling_price = VALUES(selling_price), description = VALUES(description), tax_rate = VALUES(tax_rate)`,
      [newId(), ownerProfileId, product.name, product.sku, product.category, `${product.category} supply item`, money(product.sell), taxRate]
    );
  }

  return warehouseIds;
}

async function seedMasterAccounting(conn, companyId, ownerProfileId, defaults) {
  await conn.execute(
    `INSERT INTO fiscal_periods (id, company_id, period_name, start_date, end_date, status, allow_backdated_posting, created_at, updated_at)
     VALUES (?, ?, ?, ?, ?, 'open', 0, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
     ON DUPLICATE KEY UPDATE status = VALUES(status), allow_backdated_posting = VALUES(allow_backdated_posting)`,
    [newId(), companyId, "FY 2025/26", "2025-04-01", "2026-03-31"]
  );

  const sequenceRows = [
    ["sales_invoice", "SI-2026"],
    ["sales_order", "SO-2026"],
    ["sales_quote", "SQ-2026"],
    ["purchase_order", "PO-2026"],
    ["purchase_bill", "PB-2026"],
    ["goods_receipt", "GR-2026"],
    ["sales_credit_note", "SCN-2026"],
    ["purchase_debit_note", "PDN-2026"],
    ["payment", "PAY-2026"],
  ];
  for (const [documentType, prefix] of sequenceRows) {
    await conn.execute(
      `INSERT INTO document_sequences (id, company_id, fiscal_period_id, document_type, prefix, next_number, reset_rule, is_active, created_at, updated_at)
       VALUES (?, ?, NULL, ?, ?, 1, 'yearly', 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
       ON DUPLICATE KEY UPDATE next_number = VALUES(next_number), is_active = 1`,
      [newId(), companyId, documentType, prefix]
    );
  }

  await conn.execute(
    `INSERT INTO bank_accounts (id, company_id, gl_account_id, account_name, bank_name, account_number, branch_name, currency_code, is_default, is_active)
     VALUES (?, ?, ?, ?, ?, ?, ?, 'NPR', 1, 1), (?, ?, ?, ?, ?, ?, ?, 'NPR', 0, 1)
     ON DUPLICATE KEY UPDATE account_name = VALUES(account_name), bank_name = VALUES(bank_name), branch_name = VALUES(branch_name), is_default = VALUES(is_default), is_active = 1`,
    [
      newId(), companyId, defaults.bank?.id || null, "Demo Operating Bank Account", "Nabil Bank", "001-DEMO-0001", "Kathmandu Main Branch",
      newId(), companyId, defaults.cashOnHand?.id || null, "Demo Cash Box", "Cash Desk", "CASH-DEMO-0001", "Head Office",
    ]
  );

  const taxRows = [
    { code: "VAT13", name: "VAT 13%", type: "vat", rate: 13 },
    { code: "ZERO", name: "Zero Rated", type: "zero_rated", rate: 0 },
    { code: "EXEMPT", name: "Tax Exempt", type: "exempt", rate: 0 },
  ];

  for (const row of taxRows) {
    await conn.execute(
      `INSERT INTO tax_codes (id, company_id, user_id, code, name, tax_type, rate_percent, output_tax_account_id, input_tax_account_id, is_active)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
       ON DUPLICATE KEY UPDATE name = VALUES(name), tax_type = VALUES(tax_type), rate_percent = VALUES(rate_percent), output_tax_account_id = VALUES(output_tax_account_id), input_tax_account_id = VALUES(input_tax_account_id), is_active = 1`,
      [newId(), companyId, ownerProfileId, row.code, row.name, row.type, row.rate, defaults.outputVatPayable?.id || null, defaults.inputVat?.id || null]
    );
  }

  await conn.execute(
    `INSERT INTO approval_workflows (id, company_id, document_type, workflow_name, require_approval_before_post, is_active, created_by_user_id)
     VALUES (?, ?, 'sales_invoice', 'Sales Invoice Approval', 1, 1, ?), (?, ?, 'purchase_bill', 'Purchase Bill Approval', 1, 1, ?)
     ON DUPLICATE KEY UPDATE workflow_name = VALUES(workflow_name), is_active = 1`,
    [newId(), companyId, ownerProfileId, newId(), companyId, ownerProfileId]
  );

  const [workflows] = await conn.execute(
    `SELECT id, document_type FROM approval_workflows WHERE company_id = ? AND document_type IN ('sales_invoice', 'purchase_bill')`,
    [companyId]
  );
  const workflowByType = new Map(workflows.map((row) => [row.document_type, row.id]));
  for (const documentType of ["sales_invoice", "purchase_bill"]) {
    const workflowId = workflowByType.get(documentType);
    if (!workflowId) continue;
    await conn.execute(`DELETE FROM approval_steps WHERE workflow_id = ?`, [workflowId]);
    await conn.execute(
      `INSERT INTO approval_steps (id, workflow_id, step_no, step_name, approver_role, min_approvals, is_active)
       VALUES (?, ?, 1, 'Manager Review', 'manager', 1, 1), (?, ?, 2, 'Finance Review', 'finance', 1, 1)`,
      [newId(), workflowId, newId(), workflowId]
    );
  }
}

function makeLine(docId, lineNo, description, quantityValue, unitPriceValue, taxRate = 13, itemId = null) {
  const quantity = qty(quantityValue);
  const unitPrice = qty(unitPriceValue);
  const lineSubtotal = money(quantity * unitPrice);
  const lineTax = money((lineSubtotal * taxRate) / 100);
  const lineTotal = money(lineSubtotal + lineTax);
  return {
    id: newId(),
    line_no: lineNo,
    item_id: itemId,
    description,
    quantity,
    unit_price: unitPrice,
    discount_type: 'none',
    discount_value: 0,
    discount_amount: 0,
    tax_code_id: null,
    tax_rate: taxRate,
    line_subtotal: lineSubtotal,
    line_tax_amount: lineTax,
    line_total: lineTotal,
  };
}

function totalsFromLines(lines) {
  return lines.reduce(
    (acc, line) => ({
      subtotal_amount: money(acc.subtotal_amount + line.line_subtotal),
      discount_amount: money(acc.discount_amount),
      taxable_amount: money(acc.taxable_amount + line.line_subtotal),
      tax_amount: money(acc.tax_amount + line.line_tax_amount),
      total_amount: money(acc.total_amount + line.line_total),
    }),
    { subtotal_amount: 0, discount_amount: 0, taxable_amount: 0, tax_amount: 0, total_amount: 0 }
  );
}

async function seedDocuments(conn, companyId, ownerProfileId, defaults, counterparties) {
  const customer = counterparties.customers[0];
  const vendor = counterparties.vendors[0];

  const salesQuoteLines = [
    makeLine(null, 1, "Notebook A4 Ruled (10pc)", 40, 450, 13),
    makeLine(null, 2, "LED Bulb 12W (pack of 4)", 15, 899, 13),
  ];
  const salesQuoteTotals = totalsFromLines(salesQuoteLines);
  const salesQuoteId = newId();
  await conn.execute(
    `INSERT INTO sales_quote_headers (id, company_id, user_id, quote_no, business_relationship_id, counterparty_id, customer_id, customer_name, customer_legal_name, customer_email, quote_date, valid_until, status, subtotal_amount, tax_amount, total_amount, sequence_id, notes, created_by_user_id)
     VALUES (?, ?, ?, 'SQ-2026-0001', NULL, ?, NULL, ?, ?, ?, '2026-05-01', '2026-05-31', 'sent', ?, ?, ?, ?, ?, ?)` ,
    [salesQuoteId, companyId, ownerProfileId, customer.id, customer.display_name, customer.legal_name, customer.email, salesQuoteTotals.subtotal_amount, salesQuoteTotals.tax_amount, salesQuoteTotals.total_amount, newId(), 'Demo sales quote', ownerProfileId]
  );
  for (const line of salesQuoteLines) {
    await conn.execute(
      `INSERT INTO sales_quote_lines (id, sales_quote_id, line_no, item_id, description, quantity, unit_price, line_total)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
      [line.id, salesQuoteId, line.line_no, null, line.description, line.quantity, line.unit_price, line.line_total]
    );
  }

  const salesOrderId = newId();
  const salesOrderLines = [
    makeLine(null, 1, "Notebook A4 Ruled (10pc)", 40, 450, 13),
    makeLine(null, 2, "LED Bulb 12W (pack of 4)", 15, 899, 13),
  ];
  const salesOrderTotals = totalsFromLines(salesOrderLines);
  await conn.execute(
    `INSERT INTO sales_order_headers (id, company_id, user_id, order_no, sales_quote_id, counterparty_id, customer_id, customer_name, customer_legal_name, customer_email, order_date, expected_invoice_date, status, subtotal_amount, total_amount, sequence_id, notes, created_by_user_id)
     VALUES (?, ?, ?, 'SO-2026-0001', ?, ?, NULL, ?, ?, ?, '2026-05-03', '2026-05-08', 'accepted', ?, ?, ?, ?, ?)` ,
    [salesOrderId, companyId, ownerProfileId, salesQuoteId, customer.id, customer.display_name, customer.legal_name, customer.email, salesOrderTotals.subtotal_amount, salesOrderTotals.total_amount, newId(), 'Demo sales order', ownerProfileId]
  );
  for (const line of salesOrderLines) {
    await conn.execute(
      `INSERT INTO sales_order_lines (id, sales_order_id, sales_quote_line_id, line_no, item_id, description, ordered_quantity, unit_price, line_total)
       VALUES (?, ?, NULL, ?, NULL, ?, ?, ?, ?)`,
      [line.id, salesOrderId, line.line_no, line.description, line.quantity, line.unit_price, line.line_total]
    );
  }

  const salesInvoiceId = newId();
  const salesInvoiceLines = [
    makeLine(null, 1, "Notebook A4 Ruled (10pc)", 40, 450, 13),
    makeLine(null, 2, "LED Bulb 12W (pack of 4)", 15, 899, 13),
  ];
  const salesInvoiceTotals = totalsFromLines(salesInvoiceLines);
  await conn.execute(
    `INSERT INTO sales_invoice_headers (id, company_id, user_id, invoice_no, sales_quote_id, sales_order_id, counterparty_id, customer_id, customer_name, customer_legal_name, customer_email, invoice_date, due_date, status, subtotal_amount, discount_amount, taxable_amount, tax_amount, total_amount, posted_journal_entry_id, sequence_id, approval_workflow_id, approval_status, approval_current_step_no, submitted_by_user_id, submitted_at, approved_by_user_id, approved_at, notes, created_by_user_id)
     VALUES (?, ?, ?, 'SI-2026-0001', ?, ?, ?, NULL, ?, ?, ?, '2026-05-05', '2026-05-20', 'posted', ?, 0, ?, ?, ?, ?, ?, ?, 'approved', 2, ?, NOW(), ?, NOW(), ?, ?)` ,
    [salesInvoiceId, companyId, ownerProfileId, salesQuoteId, salesOrderId, customer.id, customer.display_name, customer.legal_name, customer.email, salesInvoiceTotals.subtotal_amount, salesInvoiceTotals.taxable_amount, salesInvoiceTotals.tax_amount, salesInvoiceTotals.total_amount, newId(), newId(), newId(), ownerProfileId, ownerProfileId, 'Demo sales invoice', ownerProfileId]
  );
  for (const line of salesInvoiceLines) {
    await conn.execute(
      `INSERT INTO sales_invoice_lines (id, sales_invoice_id, line_no, item_id, description, quantity, unit_price, discount_type, discount_value, discount_amount, tax_code_id, tax_rate, line_subtotal, line_tax_amount, line_total)
       VALUES (?, ?, ?, NULL, ?, ?, ?, 'none', 0, 0, NULL, ?, ?, ?, ?)` ,
      [line.id, salesInvoiceId, line.line_no, line.description, line.quantity, line.unit_price, line.tax_rate, line.line_subtotal, line.line_tax_amount, line.line_total]
    );
  }

  const purchaseOrderId = newId();
  const purchaseOrderLines = [
    makeLine(null, 1, "Fertilizer NPK 25kg", 20, 2800, 13),
    makeLine(null, 2, "Organic Basmati Rice 25kg", 18, 3200, 13),
  ];
  const purchaseOrderTotals = totalsFromLines(purchaseOrderLines);
  await conn.execute(
    `INSERT INTO purchase_order_headers (id, company_id, user_id, order_no, counterparty_id, vendor_id, vendor_legal_name, vendor_email, expected_date, status, subtotal_amount, total_amount, sequence_id, created_by_user_id)
     VALUES (?, ?, ?, 'PO-2026-0001', ?, NULL, ?, ?, '2026-05-09', 'approved', ?, ?, ?, ?)` ,
    [purchaseOrderId, companyId, ownerProfileId, vendor.id, vendor.legal_name, vendor.email, purchaseOrderTotals.subtotal_amount, purchaseOrderTotals.total_amount, newId(), ownerProfileId]
  );
  for (const line of purchaseOrderLines) {
    await conn.execute(
      `INSERT INTO purchase_order_lines (id, purchase_order_id, line_no, item_id, description, ordered_quantity, unit_cost, line_total)
       VALUES (?, ?, ?, NULL, ?, ?, ?, ?)` ,
      [line.id, purchaseOrderId, line.line_no, line.description, line.quantity, line.unit_price, line.line_total]
    );
  }

  const goodsReceiptId = newId();
  const goodsReceiptLines = [
    makeLine(null, 1, "Fertilizer NPK 25kg", 20, 2800, 13),
    makeLine(null, 2, "Organic Basmati Rice 25kg", 18, 3200, 13),
  ];
  const goodsReceiptTotals = totalsFromLines(goodsReceiptLines);
  await conn.execute(
    `INSERT INTO goods_receipt_headers (id, company_id, user_id, receipt_no, purchase_order_id, vendor_id, vendor_name, vendor_legal_name, vendor_email, receipt_date, status, posted_journal_entry_id, sequence_id, posted_at, created_by_user_id)
     VALUES (?, ?, ?, 'GR-2026-0001', ?, ?, ?, ?, ?, '2026-05-04', 'posted', ?, ?, NOW(), ?)` ,
    [goodsReceiptId, companyId, ownerProfileId, purchaseOrderId, vendor.id, vendor.display_name, vendor.legal_name, vendor.email, newId(), newId(), ownerProfileId]
  );
  for (const line of goodsReceiptLines) {
    await conn.execute(
      `INSERT INTO goods_receipt_lines (id, goods_receipt_id, line_no, purchase_order_line_id, item_id, description, ordered_quantity_snapshot, received_quantity, unit_cost, line_total)
       VALUES (?, ?, ?, NULL, NULL, ?, ?, ?, ?, ?)` ,
      [line.id, goodsReceiptId, line.line_no, line.description, line.quantity, line.quantity, line.unit_price, line.line_total]
    );
  }

  const purchaseBillId = newId();
  const purchaseBillLines = [
    makeLine(null, 1, "Fertilizer NPK 25kg", 20, 2800, 13),
    makeLine(null, 2, "Organic Basmati Rice 25kg", 18, 3200, 13),
  ];
  const purchaseBillTotals = totalsFromLines(purchaseBillLines);
  await conn.execute(
    `INSERT INTO purchase_bill_headers (id, company_id, user_id, bill_no, purchase_order_id, goods_receipt_id, counterparty_id, vendor_id, vendor_name, vendor_legal_name, vendor_email, bill_date, due_date, status, subtotal_amount, discount_amount, taxable_amount, tax_amount, total_amount, posted_journal_entry_id, sequence_id, approval_workflow_id, approval_status, approval_current_step_no, submitted_by_user_id, submitted_at, approved_by_user_id, approved_at, notes, created_by_user_id)
     VALUES (?, ?, ?, 'PB-2026-0001', ?, ?, ?, NULL, ?, ?, ?, '2026-05-04', '2026-05-19', 'posted', ?, 0, ?, ?, ?, ?, ?, ?, 'approved', 2, ?, NOW(), ?, NOW(), ?, ?)` ,
    [purchaseBillId, companyId, ownerProfileId, purchaseOrderId, goodsReceiptId, vendor.id, vendor.display_name, vendor.legal_name, vendor.email, purchaseBillTotals.subtotal_amount, purchaseBillTotals.taxable_amount, purchaseBillTotals.tax_amount, purchaseBillTotals.total_amount, newId(), newId(), newId(), ownerProfileId, ownerProfileId, 'Demo purchase bill', ownerProfileId]
  );
  for (const line of purchaseBillLines) {
    await conn.execute(
      `INSERT INTO purchase_bill_lines (id, purchase_bill_id, line_no, purchase_order_line_id, goods_receipt_line_id, item_id, description, quantity, unit_cost, discount_type, discount_value, discount_amount, tax_code_id, tax_rate, line_subtotal, line_tax_amount, line_total, expense_account_id, inventory_account_id)
       VALUES (?, ?, ?, NULL, NULL, NULL, ?, ?, ?, 'none', 0, 0, NULL, ?, ?, ?, ?, NULL, NULL)` ,
      [line.id, purchaseBillId, line.line_no, line.description, line.quantity, line.unit_price, line.tax_rate, line.line_subtotal, line.line_tax_amount, line.line_total]
    );
  }

  const salesCreditNoteId = newId();
  await conn.execute(
    `INSERT INTO sales_credit_note_headers (id, company_id, user_id, credit_note_number, related_sales_invoice_id, customer_id, customer_legal_name, credit_note_date, status, subtotal_amount, discount_amount, taxable_amount, tax_amount, total_amount, sequence_id, reason, notes, created_by_user_id)
     VALUES (?, ?, ?, 'SCN-2026-0001', ?, ?, ?, '2026-05-10', 'posted', 450.00, 0, 450.00, 58.50, 508.50, ?, ?, ?, ?)` ,
    [salesCreditNoteId, companyId, ownerProfileId, salesInvoiceId, customer.id, customer.legal_name, newId(), 'Customer return on damaged stock', 'Demo sales credit note', ownerProfileId]
  );
  await conn.execute(
    `INSERT INTO sales_credit_note_lines (id, sales_credit_note_id, line_no, item_id, description, quantity, unit_price, discount_type, discount_value, discount_amount, tax_code_id, tax_rate, line_subtotal, line_tax_amount, line_total, return_to_stock)
     VALUES (?, ?, 1, NULL, 'Notebook A4 Ruled (10pc)', 1, 450.00, 'none', 0, 0, NULL, 13, 450.00, 58.50, 508.50, 1)` ,
    [newId(), salesCreditNoteId]
  );

  const purchaseDebitNoteId = newId();
  await conn.execute(
    `INSERT INTO purchase_debit_note_headers (id, company_id, user_id, debit_note_number, related_purchase_bill_id, vendor_id, vendor_legal_name, debit_note_date, status, subtotal_amount, discount_amount, taxable_amount, tax_amount, total_amount, sequence_id, reason, notes, created_by_user_id)
     VALUES (?, ?, ?, 'PDN-2026-0001', ?, ?, ?, '2026-05-11', 'posted', 2800.00, 0, 2800.00, 364.00, 3164.00, ?, ?, ?, ?)` ,
    [purchaseDebitNoteId, companyId, ownerProfileId, purchaseBillId, vendor.id, vendor.legal_name, newId(), 'Supplier short shipment adjustment', 'Demo purchase debit note', ownerProfileId]
  );
  await conn.execute(
    `INSERT INTO purchase_debit_note_lines (id, purchase_debit_note_id, line_no, item_id, description, quantity, unit_cost, discount_type, discount_value, discount_amount, tax_code_id, tax_rate, line_subtotal, line_tax_amount, line_total, expense_account_id, inventory_account_id, return_to_vendor)
     VALUES (?, ?, 1, NULL, 'Fertilizer NPK 25kg', 1, 2800.00, 'none', 0, 0, NULL, 13, 2800.00, 364.00, 3164.00, NULL, NULL, 1)` ,
    [newId(), purchaseDebitNoteId]
  );

  const paymentInId = newId();
  await conn.execute(
    `INSERT INTO payments (id, company_id, payment_number, bank_account_id, counterparty_id, counterparty_role, counterparty_name, type, amount, allocated_amount, unapplied_amount, payment_date, method, reference, notes, status, posted_journal_entry_id, created_by_user_id)
     VALUES (?, ?, 'PAY-2026-0001', NULL, ?, 'customer', ?, 'incoming', ?, ?, 0, '2026-05-18', 'bank_transfer', 'NEFT-0001', 'Customer settlement against invoice', 'posted', ?, ?)` ,
    [paymentInId, companyId, customer.id, customer.display_name, salesInvoiceTotals.total_amount, salesInvoiceTotals.total_amount, newId(), ownerProfileId]
  );
  await conn.execute(
    `INSERT INTO payment_allocations (id, payment_id, invoice_id, purchase_id, sales_invoice_id, purchase_bill_id, allocated_amount)
     VALUES (?, ?, NULL, NULL, ?, NULL, ?)` ,
    [newId(), paymentInId, salesInvoiceId, salesInvoiceTotals.total_amount]
  );

  const paymentOutId = newId();
  await conn.execute(
    `INSERT INTO payments (id, company_id, payment_number, bank_account_id, counterparty_id, counterparty_role, counterparty_name, type, amount, allocated_amount, unapplied_amount, payment_date, method, reference, notes, status, posted_journal_entry_id, created_by_user_id)
     VALUES (?, ?, 'PAY-2026-0002', NULL, ?, 'vendor', ?, 'outgoing', ?, ?, 0, '2026-05-19', 'bank_transfer', 'NEFT-0002', 'Vendor settlement against bill', 'posted', ?, ?)` ,
    [paymentOutId, companyId, vendor.id, vendor.display_name, purchaseBillTotals.total_amount, purchaseBillTotals.total_amount, newId(), ownerProfileId]
  );
  await conn.execute(
    `INSERT INTO payment_allocations (id, payment_id, invoice_id, purchase_id, sales_invoice_id, purchase_bill_id, allocated_amount)
     VALUES (?, ?, NULL, NULL, NULL, ?, ?)` ,
    [newId(), paymentOutId, purchaseBillId, purchaseBillTotals.total_amount]
  );

  await conn.execute(
    `INSERT INTO journal_entries (id, company_id, fiscal_period_id, user_id, entry_number, entry_no, entry_date, source_type, source_id, posting_status, status, memo, created_by_user_id, posted_by_user_id, posted_at)
     VALUES (?, ?, NULL, ?, 'JE-2026-0001', 'JE-2026-0001', '2026-05-05', 'sales_invoice', ?, 'posted', 'posted', 'Sales invoice posting', ?, ?, NOW()),
            (?, ?, NULL, ?, 'JE-2026-0002', 'JE-2026-0002', '2026-05-04', 'purchase_bill', ?, 'posted', 'posted', 'Purchase bill posting', ?, ?, NOW())`,
    [newId(), companyId, ownerProfileId, salesInvoiceId, ownerProfileId, ownerProfileId, newId(), companyId, ownerProfileId, purchaseBillId, ownerProfileId, ownerProfileId]
  );

  const [journalEntries] = await conn.execute(
    `SELECT id, source_type FROM journal_entries WHERE company_id = ? AND source_type IN ('sales_invoice', 'purchase_bill') ORDER BY created_at DESC`,
    [companyId]
  );
  const jeBySource = new Map(journalEntries.map((row) => [row.source_type, row.id]));

  await conn.execute(
    `INSERT INTO journal_lines (id, journal_entry_id, line_no, account_id, account_code, description, debit_amount, credit_amount)
     VALUES
       (?, ?, 1, ?, ?, 'Accounts Receivable', ?, 0),
       (?, ?, 2, ?, ?, 'Sales Revenue', 0, ?),
       (?, ?, 3, ?, ?, 'Output VAT Payable', 0, ?),
       (?, ?, 1, ?, ?, 'Inventory / Purchases', ?, 0),
       (?, ?, 2, ?, ?, 'Input VAT', ?, 0),
       (?, ?, 3, ?, ?, 'Accounts Payable', 0, ?)` ,
    [
      newId(), jeBySource.get('sales_invoice') || null, defaults.accountsReceivable?.id || null, DEFAULT_ACCOUNT_CODES.accountsReceivable, salesInvoiceTotals.total_amount,
      newId(), jeBySource.get('sales_invoice') || null, defaults.salesRevenue?.id || null, DEFAULT_ACCOUNT_CODES.salesRevenue, salesInvoiceTotals.subtotal_amount,
      newId(), jeBySource.get('sales_invoice') || null, defaults.outputVatPayable?.id || null, DEFAULT_ACCOUNT_CODES.outputVatPayable, salesInvoiceTotals.tax_amount,
      newId(), jeBySource.get('purchase_bill') || null, defaults.inventory?.id || null, DEFAULT_ACCOUNT_CODES.inventory, purchaseBillTotals.subtotal_amount,
      newId(), jeBySource.get('purchase_bill') || null, defaults.inputVat?.id || null, DEFAULT_ACCOUNT_CODES.inputVat, purchaseBillTotals.tax_amount,
      newId(), jeBySource.get('purchase_bill') || null, defaults.accountsPayable?.id || null, DEFAULT_ACCOUNT_CODES.accountsPayable, purchaseBillTotals.total_amount,
    ]
  );

  await conn.execute(
    `INSERT INTO tax_transactions (id, company_id, tax_code_id, source_type, source_id, source_line_id, tax_direction, counterparty_id, counterparty_name, document_number, transaction_date, taxable_amount, tax_amount, posted_journal_entry_id)
     VALUES
       (?, ?, (SELECT id FROM tax_codes WHERE company_id = ? AND code = 'VAT13' LIMIT 1), 'sales_invoice_line', ?, NULL, 'output', ?, ?, 'SI-2026-0001', '2026-05-05', ?, ?, ?),
       (?, ?, (SELECT id FROM tax_codes WHERE company_id = ? AND code = 'VAT13' LIMIT 1), 'purchase_bill_line', ?, NULL, 'input', ?, ?, 'PB-2026-0001', '2026-05-04', ?, ?, ?)` ,
    [
      newId(), companyId, companyId, salesInvoiceId, customer.id, customer.display_name, salesInvoiceTotals.subtotal_amount, salesInvoiceTotals.tax_amount, jeBySource.get('sales_invoice') || null,
      newId(), companyId, companyId, purchaseBillId, vendor.id, vendor.display_name, purchaseBillTotals.subtotal_amount, purchaseBillTotals.tax_amount, jeBySource.get('purchase_bill') || null,
    ]
  );

  await conn.execute(
    `INSERT INTO audit_logs (id, user_id, company_id, actor_user_id, entity_type, entity_id, action_type, action, reason, before_state, after_state, ip_address, user_agent, http_method, method, endpoint, route, status_code, request_body)
     VALUES
       (?, ?, ?, ?, 'sales_invoice', ?, 'create', 'Created sales invoice', 'demo seed', JSON_OBJECT('before', NULL), JSON_OBJECT('invoice_no', 'SI-2026-0001'), '127.0.0.1', 'seed-script', 'POST', 'POST', '/api/sales-invoices', '/api/sales-invoices', 201, JSON_OBJECT('source', 'seed')),
       (?, ?, ?, ?, 'purchase_bill', ?, 'create', 'Created purchase bill', 'demo seed', JSON_OBJECT('before', NULL), JSON_OBJECT('bill_no', 'PB-2026-0001'), '127.0.0.1', 'seed-script', 'POST', 'POST', '/api/purchase-bills', '/api/purchase-bills', 201, JSON_OBJECT('source', 'seed'))`,
    [newId(), ownerProfileId, companyId, ownerProfileId, salesInvoiceId, newId(), ownerProfileId, companyId, ownerProfileId, purchaseBillId]
  );

  await conn.execute(
    `INSERT INTO khalti_vendor_payment_sessions (id, company_id, payment_id, pidx, txn_id, amount, status, raw_request, raw_response)
     VALUES (?, ?, ?, 'PX-2026-DEMO-0001', 'TXN-2026-DEMO-0001', ?, 'completed', JSON_OBJECT('purpose', 'vendor payout demo'), JSON_OBJECT('message', 'seeded'))`,
    [newId(), companyId, paymentOutId, purchaseBillTotals.total_amount]
  );

  return {
    salesInvoiceId,
    purchaseBillId,
    salesQuoteId,
    salesOrderId,
    goodsReceiptId,
  };
}

async function main() {
  loadEnvFile(ROOT_ENV);

  if (DRY_RUN) {
    console.log("[seed-demo-data] Dry run only. Planned sections:");
    console.log(`- 10 dummy accounts with shared password ${SHARED_PASSWORD}`);
    console.log("- 1 demo company + 1 approval owner");
    console.log("- chart_of_accounts defaults via ChartOfAccountsService");
    console.log("- counterparties, clients, vendors, items, warehouses, stock_movements");
    console.log("- fiscal_periods, document_sequences, tax_codes, bank_accounts");
    console.log("- sales_quote/order/invoice, purchase_order/receipt/bill");
    console.log("- credit note, debit note, payments, allocations, journal entries, audit logs");
    return;
  }

  let mysql;
  try {
    mysql = require("mysql2/promise");
  } catch (_error) {
    mysql = require("../finflow-backend/node_modules/mysql2/promise");
  }

  const adminPool = mysql.createPool({
    host: process.env.DB_HOST || "127.0.0.1",
    user: process.env.DB_USER || "root",
    password: process.env.DB_PASSWORD || "",
    waitForConnections: true,
    multipleStatements: true,
    connectionLimit: 1,
  });

  await adminPool.execute(`CREATE DATABASE IF NOT EXISTS ${process.env.DB_NAME || "finflow_smb"} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci`);
  await adminPool.end();

  const pool = mysql.createPool({
    host: process.env.DB_HOST || "127.0.0.1",
    user: process.env.DB_USER || "root",
    password: process.env.DB_PASSWORD || "",
    database: process.env.DB_NAME || "finflow_smb",
    waitForConnections: true,
    multipleStatements: true,
    connectionLimit: 5,
  });

  const [tableRows] = await pool.query("SHOW TABLES LIKE 'profiles'");
  if (!tableRows.length) {
    const schemaPath = path.join(__dirname, "../mysql-import-schema.sql");
    const schemaSql = fs.readFileSync(schemaPath, "utf8");
    await pool.query(schemaSql);
  }

  const conn = await pool.getConnection();
  try {
    await conn.beginTransaction();

    const companyId = newId();
    const ownerProfileId = await ensureIdAndPassword(conn, ACCOUNTS[0], SHARED_PASSWORD_HASH, companyId);
    const profileIds = [ownerProfileId];
    for (const account of ACCOUNTS.slice(1)) {
      profileIds.push(await ensureIdAndPassword(conn, account, SHARED_PASSWORD_HASH, companyId));
    }

    await conn.execute(
      `INSERT INTO companies (id, legacy_profile_id, owner_profile_id, legal_name, trade_name, pan_vat_number, registration_number, base_currency, timezone, fiscal_year_start_month, country_code, status)
       VALUES (?, ?, ?, ?, ?, ?, ?, 'NPR', 'Asia/Kathmandu', 4, 'NP', 'active')
       ON DUPLICATE KEY UPDATE legal_name = VALUES(legal_name), trade_name = VALUES(trade_name), pan_vat_number = VALUES(pan_vat_number), registration_number = VALUES(registration_number), status = VALUES(status)`,
      [companyId, ownerProfileId, ownerProfileId, COMPANY_NAME, TRADE_NAME, `PAN-${companyId.slice(0, 8).toUpperCase()}`, `REG-${companyId.slice(0, 8).toUpperCase()}`]
    );

    const chartService = new ChartOfAccountsService(pool);
    await chartService.seedDefaultAccountsForCompany(companyId);
    const defaults = await getDefaults(pool, companyId);

    const customers = await seedCounterparties(conn, companyId, ownerProfileId, CUSTOMERS, 'customer');
    const vendors = await seedCounterparties(conn, companyId, ownerProfileId, VENDORS, 'vendor');

    await seedMasterAccounting(conn, companyId, ownerProfileId, defaults);
    await seedInventory(conn, companyId, ownerProfileId, defaults);
    await seedDocuments(conn, companyId, ownerProfileId, defaults, { customers, vendors });

    await conn.commit();

    console.log("[seed-demo-data] Seed completed successfully.");
    console.log(`- company: ${COMPANY_NAME}`);
    console.log(`- accounts created: ${profileIds.length}`);
    console.log(`- shared password: ${SHARED_PASSWORD}`);
    console.log(`- owner login: ${ACCOUNTS[0].email}`);
  } catch (error) {
    await conn.rollback();
    console.error("[seed-demo-data] FAILED:", error.message);
    process.exitCode = 1;
  } finally {
    conn.release();
    await pool.end();
  }
}

main();
