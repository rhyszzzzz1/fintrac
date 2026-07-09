"use strict";

/**
 * Comprehensive end-to-end demo seeder for FinFlow SMB.
 *
 * Creates N independent businesses (each its own company + login), each with:
 *   - KYC approved, company settings, chart of accounts, fiscal period,
 *     document sequences, tax codes, bank accounts, warehouses
 *   - Distinct inventory items (+ opening stock) and legacy inventory rows
 *   - External customers/vendors (counterparties + legacy clients/vendors)
 *   - A full document chain: sales quote -> order -> invoice (posted) + credit note,
 *     purchase order -> goods receipt -> bill (posted) + debit note
 *   - Posted payments (incoming/outgoing) with allocations
 *   - Balanced journal entries, tax transactions, stock movements, audit logs
 *   - A completed Khalti vendor payment session
 *
 * Then it randomly links the businesses as buyer/seller using the real
 * BusinessRelationshipService (which also mirrors legacy clients/vendors both ways).
 *
 * Usage:
 *   node scripts/seedFullDemo.cjs            # seed (idempotent: clears prior demo data)
 *   node scripts/seedFullDemo.cjs --keep     # do not clear prior demo data
 */

const path = require("path");
const crypto = require("crypto");
const bcrypt = require("bcryptjs");
const mysql = require("mysql2/promise");

require("dotenv").config({ path: path.join(__dirname, "..", "..", ".env") });

const { ChartOfAccountsService, DEFAULT_ACCOUNT_CODES } = require("../services/chartOfAccountsService");
const { CounterpartyService } = require("../services/counterpartyService");
const { BusinessRelationshipService } = require("../services/businessRelationshipService");

const DEMO_DOMAIN = "demo.finflow";
const SHARED_PASSWORD = "Finflow@123";
const KEEP = process.argv.includes("--keep");

const newId = () => crypto.randomUUID();
const money = (v) => Number(Number(v || 0).toFixed(2));
const qty = (v) => Number(Number(v || 0).toFixed(4));
const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
const randInt = (lo, hi) => lo + Math.floor(Math.random() * (hi - lo + 1));

// ---------------------------------------------------------------- catalog ----

const COMPANIES = [
  { key: "acme", legal: "Acme Traders Pvt. Ltd.", trade: "Acme Traders", owner: "Asha Sharma" },
  { key: "himalayan", legal: "Himalayan Distributors Pvt. Ltd.", trade: "Himalayan Distributors", owner: "Bikash Thapa" },
  { key: "everest", legal: "Everest Supplies Pvt. Ltd.", trade: "Everest Supplies", owner: "Chitra Gurung" },
  { key: "kathmandu", legal: "Kathmandu Retail Pvt. Ltd.", trade: "Kathmandu Retail", owner: "Dipak K.C." },
  { key: "pokhara", legal: "Pokhara Wholesale Pvt. Ltd.", trade: "Pokhara Wholesale", owner: "Elena Tamang" },
  { key: "lumbini", legal: "Lumbini Agro Pvt. Ltd.", trade: "Lumbini Agro", owner: "Firoz Ansari" },
  { key: "annapurna", legal: "Annapurna Foods Pvt. Ltd.", trade: "Annapurna Foods", owner: "Gita Maharjan" },
  { key: "sagarmatha", legal: "Sagarmatha Electronics Pvt. Ltd.", trade: "Sagarmatha Electronics", owner: "Hari Pradhan" },
];

// 24 products; each company gets a rotating slice so inventories differ.
const CATALOG = [
  { name: "Organic Basmati Rice 25kg", sku: "GRAIN-01", cat: "Food", purchase: 3200, sell: 3890 },
  { name: "Cold-Pressed Mustard Oil 1L", sku: "OIL-01", cat: "Food", purchase: 285, sell: 350 },
  { name: "Whole Milk Powder 500g", sku: "DAIRY-01", cat: "Food", purchase: 420, sell: 495 },
  { name: "LED Bulb 12W (pack of 4)", sku: "ELEC-01", cat: "Electrical", purchase: 680, sell: 899 },
  { name: "Stainless Steel Cookware Set", sku: "KIT-01", cat: "Kitchen", purchase: 4500, sell: 5490 },
  { name: "Notebook A4 Ruled (10pc)", sku: "STA-01", cat: "Stationery", purchase: 320, sell: 450 },
  { name: "Cotton T-Shirt Unisex L", sku: "APP-01", cat: "Apparel", purchase: 450, sell: 790 },
  { name: "Galvanized Roofing Sheet", sku: "BLD-01", cat: "Building", purchase: 920, sell: 1150 },
  { name: "Fertilizer NPK 25kg", sku: "AGR-01", cat: "Agriculture", purchase: 2800, sell: 3250 },
  { name: "Dishwasher Liquid 2L", sku: "HHM-01", cat: "Household", purchase: 195, sell: 275 },
  { name: "Aluminium Laptop Stand", sku: "ACC-01", cat: "Electronics", purchase: 1200, sell: 1790 },
  { name: "Wooden Office Chair", sku: "FUR-01", cat: "Furniture", purchase: 8500, sell: 11200 },
  { name: "Ceramic Dinner Plate Set", sku: "KIT-02", cat: "Kitchen", purchase: 1350, sell: 1690 },
  { name: "Portable Power Bank 20000mAh", sku: "ELEC-02", cat: "Electronics", purchase: 1650, sell: 2250 },
  { name: "Green Tea Bags (100pc)", sku: "FOOD-02", cat: "Food", purchase: 240, sell: 340 },
  { name: "PVC Water Pipe 20ft", sku: "BLD-02", cat: "Building", purchase: 560, sell: 720 },
  { name: "Denim Jeans Regular", sku: "APP-02", cat: "Apparel", purchase: 980, sell: 1590 },
  { name: "Solar Garden Light", sku: "ELEC-03", cat: "Electrical", purchase: 740, sell: 990 },
  { name: "Hand Sanitizer 500ml", sku: "HHM-02", cat: "Household", purchase: 120, sell: 190 },
  { name: "Wireless Mouse", sku: "ACC-02", cat: "Electronics", purchase: 480, sell: 750 },
  { name: "Steel Almirah 2-Door", sku: "FUR-02", cat: "Furniture", purchase: 12500, sell: 15900 },
  { name: "Turmeric Powder 1kg", sku: "FOOD-03", cat: "Food", purchase: 310, sell: 420 },
  { name: "Cement Bag 50kg", sku: "BLD-03", cat: "Building", purchase: 850, sell: 1050 },
  { name: "Cattle Feed 40kg", sku: "AGR-02", cat: "Agriculture", purchase: 1850, sell: 2200 },
];

const EXTERNAL_CUSTOMERS = [
  "Corner Store Pokhara", "Hotel Annapurna Supplies", "Lalitpur Retail Mart",
  "Bhaktapur Bazaar", "Thamel Mini Mart", "Butwal Trade Center",
];
const EXTERNAL_VENDORS = [
  "National Wholesale Depot", "City Import House", "Terai Agro Distributors",
  "Bagmati Suppliers", "Gandaki Trading Co", "Koshi Imports",
];

// ------------------------------------------------------------- db helpers ----

function poolConfig(withDb = true) {
  return {
    host: process.env.DB_HOST || "localhost",
    user: process.env.DB_USER || "root",
    password: process.env.DB_PASSWORD || "",
    ...(withDb ? { database: process.env.DB_NAME || "finflow_app" } : {}),
    waitForConnections: true,
    connectionLimit: 8,
    multipleStatements: true,
  };
}

async function tryExec(conn, sql, params = []) {
  try {
    const [res] = await conn.execute(sql, params);
    return res;
  } catch (e) {
    // Surface real problems but keep resilient for optional columns/tables.
    if (e.code === "ER_NO_SUCH_TABLE" || e.code === "ER_BAD_FIELD_ERROR") return null;
    throw e;
  }
}

// -------------------------------------------------------------- reset demo ---

async function resetDemo(pool) {
  const [profs] = await pool.query(`SELECT id FROM profiles WHERE email LIKE ?`, [`%@${DEMO_DOMAIN}`]);
  const profileIds = profs.map((p) => p.id);
  if (!profileIds.length) return;
  const [comps] = await pool.query(
    `SELECT id FROM companies WHERE legacy_profile_id IN (?) OR owner_profile_id IN (?)`,
    [profileIds, profileIds]
  );
  const companyIds = comps.map((c) => c.id);
  const scope = [...new Set([...profileIds, ...companyIds])];

  // (table, column) pairs to purge. Unknown columns are ignored by tryExec.
  const byCompany = [
    "sales_quote_lines", "sales_order_lines", "sales_invoice_lines", "purchase_order_lines",
    "goods_receipt_lines", "purchase_bill_lines", "sales_credit_note_lines", "purchase_debit_note_lines",
    "payment_allocations",
  ];
  // Child line tables reference parents; delete via parent id joins first is complex,
  // so delete lines by their parent headers' scope using subqueries.
  const conn = await pool.getConnection();
  try {
    const inScope = scope.map(() => "?").join(",");
    // delete line tables by joining to headers in scope
    const lineDeletes = [
      [`sales_quote_lines`, `sales_quote_id`, `sales_quote_headers`],
      [`sales_order_lines`, `sales_order_id`, `sales_order_headers`],
      [`sales_invoice_lines`, `sales_invoice_id`, `sales_invoice_headers`],
      [`purchase_order_lines`, `purchase_order_id`, `purchase_order_headers`],
      [`goods_receipt_lines`, `goods_receipt_id`, `goods_receipt_headers`],
      [`purchase_bill_lines`, `purchase_bill_id`, `purchase_bill_headers`],
      [`sales_credit_note_lines`, `sales_credit_note_id`, `sales_credit_note_headers`],
      [`purchase_debit_note_lines`, `purchase_debit_note_id`, `purchase_debit_note_headers`],
    ];
    for (const [child, fk, parent] of lineDeletes) {
      await tryExec(
        conn,
        `DELETE c FROM ${child} c JOIN ${parent} p ON p.id = c.${fk}
          WHERE p.company_id IN (${inScope}) OR p.user_id IN (${inScope})`,
        [...scope, ...scope]
      );
    }
    await tryExec(
      conn,
      `DELETE pa FROM payment_allocations pa JOIN payments p ON p.id = pa.payment_id
        WHERE p.company_id IN (${inScope})`,
      scope
    );
    await tryExec(
      conn,
      `DELETE jl FROM journal_lines jl JOIN journal_entries je ON je.id = jl.journal_entry_id
        WHERE je.company_id IN (${inScope}) OR je.user_id IN (${inScope})`,
      [...scope, ...scope]
    );

    const headerTables = {
      sales_quote_headers: ["company_id", "user_id"],
      sales_order_headers: ["company_id", "user_id"],
      sales_invoice_headers: ["company_id", "user_id"],
      purchase_order_headers: ["company_id", "user_id"],
      goods_receipt_headers: ["company_id", "user_id"],
      purchase_bill_headers: ["company_id", "user_id"],
      sales_credit_note_headers: ["company_id", "user_id"],
      purchase_debit_note_headers: ["company_id", "user_id"],
      payments: ["company_id"],
      tax_transactions: ["company_id"],
      journal_entries: ["company_id", "user_id"],
      khalti_vendor_payment_sessions: ["user_id"],
      stock_movements: ["company_id"],
      items: ["company_id"],
      warehouses: ["company_id"],
      inventory: ["user_id"],
      vendor_products: ["user_id"],
      clients: ["user_id"],
      vendors: ["user_id"],
      counterparties: ["company_id"],
      business_relationships: ["buyer_company_id", "seller_company_id", "buyer_profile_id", "seller_profile_id", "company_id"],
      chart_of_accounts: ["company_id"],
      tax_codes: ["company_id", "user_id"],
      bank_accounts: ["company_id"],
      document_sequences: ["company_id"],
      fiscal_periods: ["company_id"],
      company_settings: ["user_id"],
      kyc_status: ["user_id"],
      admin_roles: ["user_id"],
      audit_logs: ["company_id", "user_id"],
    };
    for (const [table, cols] of Object.entries(headerTables)) {
      for (const col of cols) {
        await tryExec(conn, `DELETE FROM ${table} WHERE ${col} IN (${inScope})`, scope);
      }
    }
    // counterparty_roles by counterparty scope already gone (counterparties deleted) -> orphan cleanup
    await tryExec(conn, `DELETE cr FROM counterparty_roles cr LEFT JOIN counterparties c ON c.id = cr.counterparty_id WHERE c.id IS NULL`);
    await tryExec(conn, `DELETE FROM companies WHERE id IN (${inScope})`, scope);
    await tryExec(conn, `DELETE FROM profiles WHERE id IN (${scope.map(() => "?").join(",")})`, scope);
  } finally {
    conn.release();
  }
}

// ------------------------------------------------------------ setup a biz ----

async function seedCompanyBase(conn, coaService, def, idx) {
  const profileId = newId();
  // This DB scopes ledger tables (warehouses/items/stock_movements) by company_id
  // with a FK to profiles(id): the app runs "profile-as-company". Keep company_id
  // === profile_id so resolveCompanyId() and all FKs stay consistent.
  const companyId = profileId;
  const email = `${def.key}@${DEMO_DOMAIN}`;
  const hash = await bcrypt.hash(SHARED_PASSWORD, 10);

  await conn.execute(
    `INSERT INTO profiles (id, name, email, password_hash, company_name, business_name, address, is_admin)
     VALUES (?, ?, ?, ?, ?, ?, ?, 0)`,
    [profileId, def.owner, email, hash, def.legal, def.trade, `${def.trade}, Kathmandu, Nepal`]
  );
  await conn.execute(
    `INSERT INTO kyc_status (id, user_id, status, submitted_at, reviewed_at) VALUES (?, ?, 'approved', NOW(), NOW())`,
    [newId(), profileId]
  );
  await conn.execute(
    `INSERT INTO company_settings (id, user_id, company_name, gst_number, address, currency, region)
     VALUES (?, ?, ?, ?, ?, 'NPR', 'Nepal')`,
    [newId(), profileId, def.legal, `PAN-${String(300000000 + idx * 111111)}`, `${def.trade} billing address`]
  );
  // companies.id === profileId so resolveCompanyId() returns the profile id and
  // every company_id FK (some reference companies(id), some profiles(id)) is satisfied.
  await conn.execute(
    `INSERT INTO companies (id, legacy_profile_id, owner_profile_id, legal_name, trade_name, pan_vat_number, registration_number, base_currency, timezone, fiscal_year_start_month, country_code, status)
     VALUES (?, ?, ?, ?, ?, ?, ?, 'NPR', 'Asia/Kathmandu', 4, 'NP', 'active')`,
    [companyId, profileId, profileId, def.legal, def.trade, `PAN-${String(300000000 + idx * 111111)}`, `REG-${1000 + idx}`]
  );
  if (idx === 0) {
    await conn.execute(`INSERT INTO admin_roles (id, user_id, role) VALUES (?, ?, 'admin')`, [newId(), profileId]);
  }

  return { profileId, companyId, email, def };
}

async function seedCompanyMasters(conn, biz, defaults) {
  const { companyId, profileId } = biz;

  await conn.execute(
    `INSERT INTO fiscal_periods (id, company_id, period_name, start_date, end_date, status, allow_backdated_posting)
     VALUES (?, ?, 'FY 2025/26', '2025-04-01', '2026-03-31', 'open', 1)`,
    [newId(), companyId]
  );

  const seqs = [
    ["sales_quote", "SQ"], ["sales_order", "SO"], ["sales_invoice", "SI"],
    ["purchase_order", "PO"], ["goods_receipt", "GR"], ["purchase_bill", "PB"],
    ["sales_credit_note", "SCN"], ["purchase_debit_note", "PDN"], ["payment", "PAY"],
  ];
  for (const [type, prefix] of seqs) {
    await conn.execute(
      `INSERT INTO document_sequences (id, company_id, fiscal_period_id, document_type, prefix, next_number, reset_rule, is_active)
       VALUES (?, ?, NULL, ?, ?, 5, 'yearly', 1)`,
      [newId(), companyId, type, `${prefix}-2026`]
    );
  }

  const bankGl = defaults.bank?.id || null;
  const cashGl = defaults.cashOnHand?.id || null;
  const bankId = newId();
  await conn.execute(
    `INSERT INTO bank_accounts (id, company_id, gl_account_id, account_name, bank_name, account_number, branch_name, currency_code, is_default, is_active)
     VALUES (?, ?, ?, 'Operating Bank Account', 'Nabil Bank', ?, 'Kathmandu Main', 'NPR', 1, 1)`,
    [bankId, companyId, bankGl, `001-${companyId.slice(0, 6).toUpperCase()}`]
  );
  await conn.execute(
    `INSERT INTO bank_accounts (id, company_id, gl_account_id, account_name, bank_name, account_number, branch_name, currency_code, is_default, is_active)
     VALUES (?, ?, ?, 'Cash Box', 'Cash Desk', ?, 'Head Office', 'NPR', 0, 1)`,
    [newId(), companyId, cashGl, `CASH-${companyId.slice(0, 6).toUpperCase()}`]
  );

  const taxRows = [
    ["VAT13", "VAT 13%", "vat", 13],
    ["ZERO", "Zero Rated", "zero_rated", 0],
    ["EXEMPT", "Tax Exempt", "exempt", 0],
  ];
  const vat13Id = newId();
  for (const [code, name, type, rate] of taxRows) {
    await conn.execute(
      `INSERT INTO tax_codes (id, company_id, user_id, code, name, tax_type, rate_percent, output_tax_account_id, input_tax_account_id, is_active)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)`,
      [code === "VAT13" ? vat13Id : newId(), companyId, profileId, code, name, type, rate, defaults.outputVatPayable?.id || null, defaults.inputVat?.id || null]
    );
  }

  const warehouses = [];
  for (const [name, code, isDefault] of [["Main Warehouse", "MAIN", 1], ["Retail Floor", "RETAIL", 0]]) {
    const id = newId();
    warehouses.push(id);
    await conn.execute(
      `INSERT INTO warehouses (id, company_id, name, code, is_default, is_active) VALUES (?, ?, ?, ?, ?, 1)`,
      [id, companyId, name, code, isDefault]
    );
  }

  return { bankId, vat13Id, warehouses };
}

async function seedCompanyInventory(conn, biz, warehouses, idx) {
  const { companyId, profileId } = biz;
  // rotating slice of 7 products, different per company
  const start = (idx * 3) % CATALOG.length;
  const products = [];
  for (let i = 0; i < 7; i += 1) products.push(CATALOG[(start + i) % CATALOG.length]);

  const items = [];
  for (let i = 0; i < products.length; i += 1) {
    const p = products[i];
    const itemId = newId();
    const warehouseId = warehouses[i % warehouses.length];
    const openingQty = randInt(80, 400);
    const cost = money(p.purchase);
    await conn.execute(
      `INSERT INTO items (id, company_id, name, sku, description, unit_of_measure, default_purchase_price, default_selling_price, costing_method_hint, is_active)
       VALUES (?, ?, ?, ?, ?, 'pcs', ?, ?, 'weighted_average', 1)`,
      [itemId, companyId, p.name, `${p.sku}-${idx}`, `${p.cat} item`, cost, money(p.sell)]
    );
    await conn.execute(
      `INSERT INTO stock_movements (id, company_id, item_id, warehouse_id, movement_type, quantity_delta, unit_cost, total_cost, reference_type, reference_id, reason, created_by_user_id)
       VALUES (?, ?, ?, ?, 'opening', ?, ?, ?, 'opening_balance', ?, 'Opening stock', ?)`,
      [newId(), companyId, itemId, warehouseId, qty(openingQty), cost, money(openingQty * cost), newId(), profileId]
    );
    // legacy inventory row (read by legacy inventory UI paths)
    await conn.execute(
      `INSERT INTO inventory (id, user_id, product_name, sku, category, description, stock_quantity, purchase_price, selling_price, tax_rate, vendor_name, payment_type, item_id, warehouse_id)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 13, ?, 'credit', ?, ?)`,
      [newId(), profileId, p.name, `${p.sku}-${idx}`, p.cat, `${p.cat} item`, Math.trunc(openingQty), cost, money(p.sell), pick(EXTERNAL_VENDORS), itemId, warehouseId]
    );
    await conn.execute(
      `INSERT INTO vendor_products (id, user_id, product_name, sku, category, description, selling_price, tax_rate)
       VALUES (?, ?, ?, ?, ?, ?, ?, 13)`,
      [newId(), profileId, p.name, `${p.sku}-${idx}`, p.cat, `${p.cat} supply item`, money(p.sell)]
    );
    items.push({ id: itemId, ...p, cost, warehouseId });
  }
  return items;
}

async function seedCompanyCounterparties(conn, biz, idx) {
  const { companyId, profileId } = biz;
  const customers = [];
  const vendors = [];

  const custNames = [EXTERNAL_CUSTOMERS[idx % EXTERNAL_CUSTOMERS.length], EXTERNAL_CUSTOMERS[(idx + 3) % EXTERNAL_CUSTOMERS.length]];
  const vendNames = [EXTERNAL_VENDORS[idx % EXTERNAL_VENDORS.length], EXTERNAL_VENDORS[(idx + 3) % EXTERNAL_VENDORS.length]];

  for (const name of custNames) {
    const cpId = newId();
    await conn.execute(
      `INSERT INTO counterparties (id, company_id, linked_profile_id, display_name, legal_name, tax_number, email, phone, address, is_active)
       VALUES (?, ?, NULL, ?, ?, ?, ?, ?, ?, 1)`,
      [cpId, companyId, name, `${name} Pvt. Ltd.`, `TAX-${cpId.slice(0, 8).toUpperCase()}`, `orders@${name.toLowerCase().replace(/[^a-z]+/g, "")}.example`, `98${randInt(10000000, 99999999)}`, `${name}, Nepal`]
    );
    await conn.execute(`INSERT INTO counterparty_roles (id, counterparty_id, role_type) VALUES (?, ?, 'customer')`, [newId(), cpId]);
    await conn.execute(
      `INSERT INTO clients (id, user_id, linked_profile_id, counterparty_id, client_name, email, address)
       VALUES (?, ?, NULL, ?, ?, ?, ?)`,
      [newId(), profileId, cpId, name, `orders@${name.toLowerCase().replace(/[^a-z]+/g, "")}.example`, `${name}, Nepal`]
    );
    customers.push({ id: cpId, name, legal: `${name} Pvt. Ltd.`, email: `orders@${name.toLowerCase().replace(/[^a-z]+/g, "")}.example` });
  }

  for (const name of vendNames) {
    const cpId = newId();
    await conn.execute(
      `INSERT INTO counterparties (id, company_id, linked_profile_id, display_name, legal_name, tax_number, email, phone, address, is_active)
       VALUES (?, ?, NULL, ?, ?, ?, ?, ?, ?, 1)`,
      [cpId, companyId, name, `${name} Pvt. Ltd.`, `TAX-${cpId.slice(0, 8).toUpperCase()}`, `sales@${name.toLowerCase().replace(/[^a-z]+/g, "")}.example`, `98${randInt(10000000, 99999999)}`, `${name}, Nepal`]
    );
    await conn.execute(`INSERT INTO counterparty_roles (id, counterparty_id, role_type) VALUES (?, ?, 'vendor')`, [newId(), cpId]);
    await conn.execute(
      `INSERT INTO vendors (id, user_id, linked_profile_id, counterparty_id, vendor_name, email, address)
       VALUES (?, ?, NULL, ?, ?, ?, ?)`,
      [newId(), profileId, cpId, name, `sales@${name.toLowerCase().replace(/[^a-z]+/g, "")}.example`, `${name}, Nepal`]
    );
    vendors.push({ id: cpId, name, legal: `${name} Pvt. Ltd.`, email: `sales@${name.toLowerCase().replace(/[^a-z]+/g, "")}.example` });
  }

  return { customers, vendors };
}

function lineOf(itemId, desc, quantity, unitPrice, taxRate = 13) {
  const q = qty(quantity);
  const up = money(unitPrice);
  const sub = money(q * up);
  const tax = money((sub * taxRate) / 100);
  return { id: newId(), item_id: itemId, description: desc, quantity: q, unit_price: up, tax_rate: taxRate, line_subtotal: sub, line_tax_amount: tax, line_total: money(sub + tax) };
}

function sumLines(lines) {
  return lines.reduce((a, l) => ({
    subtotal: money(a.subtotal + l.line_subtotal),
    tax: money(a.tax + l.line_tax_amount),
    total: money(a.total + l.line_total),
  }), { subtotal: 0, tax: 0, total: 0 });
}

async function addJournal(conn, biz, jeId, entryNo, date, sourceType, sourceId, memo, lines) {
  const { companyId, profileId } = biz;
  await conn.execute(
    `INSERT INTO journal_entries (id, company_id, user_id, entry_number, entry_no, entry_date, source_type, source_id, posting_status, status, memo, created_by_user_id, posted_by_user_id, posted_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'posted', 'posted', ?, ?, ?, NOW())`,
    [jeId, companyId, profileId, entryNo, entryNo, date, sourceType, sourceId, memo, profileId, profileId]
  );
  let lineNo = 1;
  for (const l of lines) {
    await conn.execute(
      `INSERT INTO journal_lines (id, journal_entry_id, line_no, line_order, account_id, account_code, description, debit, credit, debit_amount, credit_amount)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      [newId(), jeId, lineNo, lineNo, l.accountId || null, l.code, l.desc, l.debit || 0, l.credit || 0, l.debit || 0, l.credit || 0]
    );
    lineNo += 1;
  }
  return jeId;
}

async function seedCompanyDocuments(conn, biz, defaults, items, cps, idx) {
  const { companyId, profileId, bankId } = biz;
  const customer = cps.customers[0];
  const vendor = cps.vendors[0];
  const n = (base) => `${base}-2026-${String(idx + 1).padStart(2, "0")}01`;

  const acct = (key) => defaults[key]?.id || null;
  const code = (key) => DEFAULT_ACCOUNT_CODES[key];

  // pick two items for sales, two (different) for purchase
  const sItems = [items[0], items[1]];
  const pItems = [items[2] || items[0], items[3] || items[1]];

  // ---- SALES: quote -> order -> invoice (posted) ----
  const sqLines = sItems.map((it) => lineOf(it.id, it.name, randInt(10, 40), it.sell));
  const sqT = sumLines(sqLines);
  const quoteId = newId();
  await conn.execute(
    `INSERT INTO sales_quote_headers (id, company_id, user_id, quote_no, counterparty_id, customer_name, customer_legal_name, customer_email, quote_date, valid_until, status, subtotal_amount, tax_amount, total_amount, sequence_id, notes, created_by_user_id)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, '2026-05-01', '2026-05-31', 'sent', ?, ?, ?, ?, 'Demo quote', ?)`,
    [quoteId, companyId, profileId, n("SQ"), customer.id, customer.name, customer.legal, customer.email, sqT.subtotal, sqT.tax, sqT.total, newId(), profileId]
  );
  for (let i = 0; i < sqLines.length; i += 1) {
    const l = sqLines[i];
    await conn.execute(
      `INSERT INTO sales_quote_lines (id, sales_quote_id, line_no, item_id, description, quantity, unit_price, line_total) VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
      [l.id, quoteId, i + 1, l.item_id, l.description, l.quantity, l.unit_price, l.line_total]
    );
  }

  const soLines = sqLines.map((l) => ({ ...l, id: newId() }));
  const soT = sumLines(soLines);
  const orderId = newId();
  await conn.execute(
    `INSERT INTO sales_order_headers (id, company_id, user_id, order_no, sales_quote_id, counterparty_id, customer_name, customer_legal_name, customer_email, order_date, expected_invoice_date, status, subtotal_amount, total_amount, sequence_id, notes, created_by_user_id)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, '2026-05-03', '2026-05-08', 'accepted', ?, ?, ?, 'Demo order', ?)`,
    [orderId, companyId, profileId, n("SO"), quoteId, customer.id, customer.name, customer.legal, customer.email, soT.subtotal, soT.total, newId(), profileId]
  );
  for (let i = 0; i < soLines.length; i += 1) {
    const l = soLines[i];
    await conn.execute(
      `INSERT INTO sales_order_lines (id, sales_order_id, line_no, item_id, description, ordered_quantity, unit_price, line_total) VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
      [l.id, orderId, i + 1, l.item_id, l.description, l.quantity, l.unit_price, l.line_total]
    );
  }

  const siLines = sqLines.map((l) => ({ ...l, id: newId() }));
  const siT = sumLines(siLines);
  const invoiceId = newId();
  const invoiceJe = newId();
  await conn.execute(
    `INSERT INTO sales_invoice_headers (id, company_id, user_id, invoice_no, sales_quote_id, sales_order_id, counterparty_id, customer_name, customer_legal_name, customer_email, invoice_date, due_date, status, subtotal_amount, discount_amount, taxable_amount, tax_amount, total_amount, posted_journal_entry_id, sequence_id, approval_status, notes, created_by_user_id, posted_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '2026-05-05', '2026-05-20', 'posted', ?, 0, ?, ?, ?, ?, ?, 'approved', 'Demo invoice', ?, NOW())`,
    [invoiceId, companyId, profileId, n("SI"), quoteId, orderId, customer.id, customer.name, customer.legal, customer.email, siT.subtotal, siT.subtotal, siT.tax, siT.total, invoiceJe, newId(), profileId]
  );
  for (let i = 0; i < siLines.length; i += 1) {
    const l = siLines[i];
    await conn.execute(
      `INSERT INTO sales_invoice_lines (id, sales_invoice_id, line_order, line_no, item_id, description, quantity, unit_price, discount_type, discount_value, discount_amount, tax_rate, line_subtotal, line_discount, line_tax, line_tax_amount, line_total)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'none', 0, 0, ?, ?, 0, ?, ?, ?)`,
      [l.id, invoiceId, i + 1, i + 1, l.item_id, l.description, l.quantity, l.unit_price, l.tax_rate, l.line_subtotal, l.line_tax_amount, l.line_tax_amount, l.line_total]
    );
    // stock issue movement
    await conn.execute(
      `INSERT INTO stock_movements (id, company_id, item_id, warehouse_id, movement_type, quantity_delta, unit_cost, total_cost, reference_type, reference_id, reason, created_by_user_id)
       VALUES (?, ?, ?, ?, 'sale_issue', ?, ?, ?, 'sales_invoice', ?, 'Invoice issue', ?)`,
      [newId(), companyId, l.item_id, items.find((x) => x.id === l.item_id)?.warehouseId || biz.warehouses[0], qty(-l.quantity), items.find((x) => x.id === l.item_id)?.cost || 0, money(l.quantity * (items.find((x) => x.id === l.item_id)?.cost || 0)), invoiceId, profileId]
    );
  }
  // invoice journal (posted)
  await addJournal(conn, biz, invoiceJe, n("JE-SI"), "2026-05-05", "sales_invoice", invoiceId, "Sales invoice posting", [
    { code: code("accountsReceivable"), accountId: acct("accountsReceivable"), desc: "Accounts Receivable", debit: siT.total },
    { code: code("salesRevenue"), accountId: acct("salesRevenue"), desc: "Sales Revenue", credit: siT.subtotal },
    { code: code("outputVatPayable"), accountId: acct("outputVatPayable"), desc: "Output VAT", credit: siT.tax },
  ]);

  // ---- SALES CREDIT NOTE (posted) ----
  const scnLine = lineOf(sItems[0].id, sItems[0].name, 1, sItems[0].sell);
  const scnId = newId();
  await conn.execute(
    `INSERT INTO sales_credit_note_headers (id, company_id, user_id, credit_note_number, related_sales_invoice_id, counterparty_id, customer_name, customer_legal_name, credit_note_date, status, subtotal_amount, discount_amount, taxable_amount, tax_amount, total_amount, sequence_id, reason, notes, created_by_user_id, posted_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, '2026-05-10', 'posted', ?, 0, ?, ?, ?, ?, 'Customer return', 'Demo credit note', ?, NOW())`,
    [scnId, companyId, profileId, n("SCN"), invoiceId, customer.id, customer.name, customer.legal, scnLine.line_subtotal, scnLine.line_subtotal, scnLine.line_tax_amount, scnLine.line_total, newId(), profileId]
  );
  await conn.execute(
    `INSERT INTO sales_credit_note_lines (id, sales_credit_note_id, line_no, item_id, description, quantity, unit_price, discount_type, discount_value, discount_amount, tax_rate, line_subtotal, line_tax_amount, line_total, return_to_stock)
     VALUES (?, ?, 1, ?, ?, ?, ?, 'none', 0, 0, 13, ?, ?, ?, 1)`,
    [newId(), scnId, scnLine.item_id, scnLine.description, scnLine.quantity, scnLine.unit_price, scnLine.line_subtotal, scnLine.line_tax_amount, scnLine.line_total]
  );

  // ---- PURCHASE: PO -> GRN (posted) -> bill (posted) ----
  const poLines = pItems.map((it) => lineOf(it.id, it.name, randInt(15, 50), it.purchase));
  const poT = sumLines(poLines);
  const poId = newId();
  await conn.execute(
    `INSERT INTO purchase_order_headers (id, company_id, user_id, order_no, counterparty_id, vendor_name, vendor_legal_name, vendor_email, order_date, expected_date, status, subtotal_amount, total_amount, sequence_id, notes, created_by_user_id)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, '2026-05-02', '2026-05-09', 'approved', ?, ?, ?, 'Demo PO', ?)`,
    [poId, companyId, profileId, n("PO"), vendor.id, vendor.name, vendor.legal, vendor.email, poT.subtotal, poT.total, newId(), profileId]
  );
  for (let i = 0; i < poLines.length; i += 1) {
    const l = poLines[i];
    await conn.execute(
      `INSERT INTO purchase_order_lines (id, purchase_order_id, line_no, item_id, description, ordered_quantity, unit_cost, line_total) VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
      [l.id, poId, i + 1, l.item_id, l.description, l.quantity, l.unit_price, l.line_total]
    );
  }

  const grId = newId();
  await conn.execute(
    `INSERT INTO goods_receipt_headers (id, company_id, user_id, receipt_no, purchase_order_id, counterparty_id, vendor_name, vendor_legal_name, vendor_email, receipt_date, status, posted_journal_entry_id, sequence_id, posted_at, created_by_user_id)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, '2026-05-04', 'posted', ?, ?, NOW(), ?)`,
    [grId, companyId, profileId, n("GR"), poId, vendor.id, vendor.name, vendor.legal, vendor.email, newId(), newId(), profileId]
  );
  for (let i = 0; i < poLines.length; i += 1) {
    const l = poLines[i];
    await conn.execute(
      `INSERT INTO goods_receipt_lines (id, goods_receipt_id, line_no, item_id, description, ordered_quantity_snapshot, received_quantity, unit_cost, line_total) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      [newId(), grId, i + 1, l.item_id, l.description, l.quantity, l.quantity, l.unit_price, l.line_total]
    );
    await conn.execute(
      `INSERT INTO stock_movements (id, company_id, item_id, warehouse_id, movement_type, quantity_delta, unit_cost, total_cost, reference_type, reference_id, reason, created_by_user_id)
       VALUES (?, ?, ?, ?, 'purchase_receipt', ?, ?, ?, 'goods_receipt', ?, 'Goods receipt', ?)`,
      [newId(), companyId, l.item_id, items.find((x) => x.id === l.item_id)?.warehouseId || biz.warehouses[0], qty(l.quantity), l.unit_price, money(l.quantity * l.unit_price), grId, profileId]
    );
  }

  const pbLines = poLines.map((l) => ({ ...l, id: newId() }));
  const pbT = sumLines(pbLines);
  const billId = newId();
  const billJe = newId();
  await conn.execute(
    `INSERT INTO purchase_bill_headers (id, company_id, user_id, bill_no, purchase_order_id, goods_receipt_id, counterparty_id, vendor_name, vendor_legal_name, vendor_email, bill_date, due_date, status, subtotal_amount, discount_amount, taxable_amount, tax_amount, total_amount, posted_journal_entry_id, sequence_id, approval_status, notes, created_by_user_id, posted_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '2026-05-04', '2026-05-19', 'posted', ?, 0, ?, ?, ?, ?, ?, 'approved', 'Demo bill', ?, NOW())`,
    [billId, companyId, profileId, n("PB"), poId, grId, vendor.id, vendor.name, vendor.legal, vendor.email, pbT.subtotal, pbT.subtotal, pbT.tax, pbT.total, billJe, newId(), profileId]
  );
  for (let i = 0; i < pbLines.length; i += 1) {
    const l = pbLines[i];
    await conn.execute(
      `INSERT INTO purchase_bill_lines (id, purchase_bill_id, line_order, line_no, item_id, description, quantity, unit_price, unit_cost, discount_type, discount_value, discount_amount, tax_rate, line_subtotal, line_discount, line_tax, line_tax_amount, line_total)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'none', 0, 0, ?, ?, 0, ?, ?, ?)`,
      [l.id, billId, i + 1, i + 1, l.item_id, l.description, l.quantity, l.unit_price, l.unit_price, l.tax_rate, l.line_subtotal, l.line_tax_amount, l.line_tax_amount, l.line_total]
    );
  }
  await addJournal(conn, biz, billJe, n("JE-PB"), "2026-05-04", "purchase_bill", billId, "Purchase bill posting", [
    { code: code("inventory"), accountId: acct("inventory"), desc: "Inventory", debit: pbT.subtotal },
    { code: code("inputVat"), accountId: acct("inputVat"), desc: "Input VAT", debit: pbT.tax },
    { code: code("accountsPayable"), accountId: acct("accountsPayable"), desc: "Accounts Payable", credit: pbT.total },
  ]);

  // ---- PURCHASE DEBIT NOTE (posted) ----
  const pdnLine = lineOf(pItems[0].id, pItems[0].name, 1, pItems[0].purchase);
  const pdnId = newId();
  await conn.execute(
    `INSERT INTO purchase_debit_note_headers (id, company_id, user_id, debit_note_number, related_purchase_bill_id, counterparty_id, vendor_name, vendor_legal_name, debit_note_date, status, subtotal_amount, discount_amount, taxable_amount, tax_amount, total_amount, sequence_id, reason, notes, created_by_user_id, posted_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, '2026-05-11', 'posted', ?, 0, ?, ?, ?, ?, 'Short shipment', 'Demo debit note', ?, NOW())`,
    [pdnId, companyId, profileId, n("PDN"), billId, vendor.id, vendor.name, vendor.legal, pdnLine.line_subtotal, pdnLine.line_subtotal, pdnLine.line_tax_amount, pdnLine.line_total, newId(), profileId]
  );
  await conn.execute(
    `INSERT INTO purchase_debit_note_lines (id, purchase_debit_note_id, line_no, item_id, description, quantity, unit_cost, discount_type, discount_value, discount_amount, tax_rate, line_subtotal, line_tax_amount, line_total, return_to_vendor)
     VALUES (?, ?, 1, ?, ?, ?, ?, 'none', 0, 0, 13, ?, ?, ?, 1)`,
    [newId(), pdnId, pdnLine.item_id, pdnLine.description, pdnLine.quantity, pdnLine.unit_price, pdnLine.line_subtotal, pdnLine.line_tax_amount, pdnLine.line_total]
  );

  // ---- PAYMENTS (posted) + allocations + journals ----
  const payInId = newId();
  const payInJe = newId();
  await addJournal(conn, biz, payInJe, n("JE-RCPT"), "2026-05-18", "payment", payInId, "Customer receipt", [
    { code: code("bank"), accountId: acct("bank"), desc: "Bank", debit: siT.total },
    { code: code("accountsReceivable"), accountId: acct("accountsReceivable"), desc: "Accounts Receivable", credit: siT.total },
  ]);
  await conn.execute(
    `INSERT INTO payments (id, company_id, payment_number, bank_account_id, counterparty_id, counterparty_role, counterparty_name, type, amount, allocated_amount, unapplied_amount, payment_date, method, reference, notes, status, posted_journal_entry_id, created_by_user_id)
     VALUES (?, ?, ?, ?, ?, 'customer', ?, 'incoming', ?, ?, 0, '2026-05-18', 'bank_transfer', 'NEFT-IN-01', 'Receipt vs invoice', 'posted', ?, ?)`,
    [payInId, companyId, n("PAY"), bankId, customer.id, customer.name, siT.total, siT.total, payInJe, profileId]
  );
  await conn.execute(
    `INSERT INTO payment_allocations (id, payment_id, sales_invoice_id, allocated_amount) VALUES (?, ?, ?, ?)`,
    [newId(), payInId, invoiceId, siT.total]
  );

  const payOutId = newId();
  const payOutJe = newId();
  await addJournal(conn, biz, payOutJe, `JE-PAY-2026-${String(idx + 1).padStart(2, "0")}02`, "2026-05-19", "payment", payOutId, "Vendor payment", [
    { code: code("accountsPayable"), accountId: acct("accountsPayable"), desc: "Accounts Payable", debit: pbT.total },
    { code: code("bank"), accountId: acct("bank"), desc: "Bank", credit: pbT.total },
  ]);
  await conn.execute(
    `INSERT INTO payments (id, company_id, payment_number, bank_account_id, counterparty_id, counterparty_role, counterparty_name, type, amount, allocated_amount, unapplied_amount, payment_date, method, reference, notes, status, posted_journal_entry_id, created_by_user_id)
     VALUES (?, ?, ?, ?, ?, 'vendor', ?, 'outgoing', ?, ?, 0, '2026-05-19', 'bank_transfer', 'NEFT-OUT-01', 'Payment vs bill', 'posted', ?, ?)`,
    [payOutId, companyId, `PAY-2026-${String(idx + 1).padStart(2, "0")}02`, bankId, vendor.id, vendor.name, pbT.total, pbT.total, payOutJe, profileId]
  );
  await conn.execute(
    `INSERT INTO payment_allocations (id, payment_id, purchase_bill_id, allocated_amount) VALUES (?, ?, ?, ?)`,
    [newId(), payOutId, billId, pbT.total]
  );

  // ---- TAX TRANSACTIONS ----
  await conn.execute(
    `INSERT INTO tax_transactions (id, company_id, tax_code_id, source_type, source_id, tax_direction, counterparty_id, counterparty_name, document_number, transaction_date, taxable_amount, tax_amount, posted_journal_entry_id)
     VALUES (?, ?, ?, 'sales_invoice_line', ?, 'output', ?, ?, ?, '2026-05-05', ?, ?, ?)`,
    [newId(), companyId, biz.vat13Id, invoiceId, customer.id, customer.name, n("SI"), siT.subtotal, siT.tax, invoiceJe]
  );
  await conn.execute(
    `INSERT INTO tax_transactions (id, company_id, tax_code_id, source_type, source_id, tax_direction, counterparty_id, counterparty_name, document_number, transaction_date, taxable_amount, tax_amount, posted_journal_entry_id)
     VALUES (?, ?, ?, 'purchase_bill_line', ?, 'input', ?, ?, ?, '2026-05-04', ?, ?, ?)`,
    [newId(), companyId, biz.vat13Id, billId, vendor.id, vendor.name, n("PB"), pbT.subtotal, pbT.tax, billJe]
  );

  // ---- KHALTI vendor payment session (completed) ----
  await conn.execute(
    `INSERT INTO khalti_vendor_payment_sessions (id, user_id, pidx, amount, payment_date, vendor_id, allocations_json, reference, notes, document_no, status, result_payment_id, khalti_transaction_id)
     VALUES (?, ?, ?, ?, '2026-05-19', ?, ?, 'Khalti demo', 'Seeded completed session', ?, 'completed', ?, ?)`,
    [newId(), profileId, `PX-${idx}-${Date.now()}`, pbT.total, vendor.id, JSON.stringify([{ purchase_bill_id: billId, amount: pbT.total }]), n("PB"), payOutId, `TXN-${idx}-${randInt(100000, 999999)}`]
  );

  // ---- AUDIT LOGS ----
  await conn.execute(
    `INSERT INTO audit_logs (id, user_id, company_id, actor_user_id, entity_type, entity_id, action_type, action, reason, ip_address, user_agent, http_method, method, endpoint, route, status_code)
     VALUES (?, ?, ?, ?, 'sales_invoice', ?, 'create', 'Created sales invoice', 'demo seed', '127.0.0.1', 'seed', 'POST', 'POST', '/api/sales-invoices', '/api/sales-invoices', 201)`,
    [newId(), profileId, companyId, profileId, invoiceId]
  );

  return { invoiceId, billId, quoteId, orderId, grId };
}

// ------------------------------------------------------------------- main ----

async function main() {
  const dbName = process.env.DB_NAME || "finflow_app";
  const admin = await mysql.createPool(poolConfig(false));
  await admin.query(`CREATE DATABASE IF NOT EXISTS \`${dbName}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci`);
  await admin.end();

  const pool = await mysql.createPool(poolConfig(true));
  const coaService = new ChartOfAccountsService(pool);
  const counterpartyService = new CounterpartyService(pool);
  const relationshipService = new BusinessRelationshipService(pool, { counterpartyService });

  await coaService.ensureBaseSchema().catch(() => {});

  if (!KEEP) {
    process.stdout.write("Clearing prior demo data... ");
    await resetDemo(pool);
    console.log("done.");
  }

  const businesses = [];

  // ---- base + masters + inventory + counterparties + documents per company ----
  for (let idx = 0; idx < COMPANIES.length; idx += 1) {
    const def = COMPANIES[idx];
    const conn = await pool.getConnection();
    try {
      await conn.beginTransaction();
      const biz = await seedCompanyBase(conn, coaService, def, idx);
      await conn.commit();
      biz.def = def;
      businesses.push(biz);
    } catch (e) {
      await conn.rollback();
      throw e;
    } finally {
      conn.release();
    }

    // COA seeding uses its own transaction via the service
    await coaService.seedDefaultAccountsForCompany(businesses[idx].companyId);
    const defaults = await coaService.getCompanyDefaultAccounts(businesses[idx].companyId);
    businesses[idx].defaults = defaults;

    const conn2 = await pool.getConnection();
    try {
      await conn2.beginTransaction();
      const biz = businesses[idx];
      const masters = await seedCompanyMasters(conn2, biz, defaults);
      Object.assign(biz, masters);
      const items = await seedCompanyInventory(conn2, biz, masters.warehouses, idx);
      const cps = await seedCompanyCounterparties(conn2, biz, idx);
      biz.items = items;
      biz.cps = cps;
      await seedCompanyDocuments(conn2, biz, defaults, items, cps, idx);
      await conn2.commit();
      console.log(`[seeded] ${biz.def.trade}  (login: ${biz.email})`);
    } catch (e) {
      await conn2.rollback();
      console.error(`[FAILED] ${businesses[idx].def.trade}:`, e.code || "", e.message);
      throw e;
    } finally {
      conn2.release();
    }
  }

  // ---- random buyer/seller relationships between the businesses ----
  console.log("\nLinking businesses as buyer/seller (random)...");
  const pairs = new Set();
  let relCount = 0;
  for (let i = 0; i < businesses.length; i += 1) {
    const buyer = businesses[i];
    const nLinks = randInt(1, 3);
    const others = businesses.filter((_, j) => j !== i);
    // shuffle
    for (let s = others.length - 1; s > 0; s -= 1) {
      const t = Math.floor(Math.random() * (s + 1));
      [others[s], others[t]] = [others[t], others[s]];
    }
    for (let k = 0; k < nLinks && k < others.length; k += 1) {
      const seller = others[k];
      const key = `${buyer.companyId}->${seller.companyId}`;
      const reverse = `${seller.companyId}->${buyer.companyId}`;
      if (pairs.has(key) || pairs.has(reverse)) continue;
      pairs.add(key);
      const relConn = await pool.getConnection();
      try {
        await relConn.beginTransaction();
        const rel = await relationshipService.ensureAcceptedRelationship(relConn, {
          buyer_company_id: buyer.companyId,
          buyer_profile_id: buyer.profileId,
          seller_company_id: seller.companyId,
          seller_profile_id: seller.profileId,
          created_by_user_id: buyer.profileId,
          company_id: buyer.companyId,
          default_payment_terms_days: pick([15, 30, 45]),
          credit_limit: pick([100000, 250000, 500000]),
          notes: `${buyer.def.trade} buys from ${seller.def.trade}`,
        });
        // mirror into legacy clients/vendors so each side sees the other by name
        await relationshipService.syncLegacyCounterpartiesFromRelationship(relConn, rel);
        await relConn.commit();
        relCount += 1;
        console.log(`  ${buyer.def.trade}  (buyer)  <->  ${seller.def.trade}  (seller)`);
      } catch (e) {
        await relConn.rollback();
        console.warn(`  skip ${buyer.def.trade}->${seller.def.trade}: ${e.message}`);
      } finally {
        relConn.release();
      }
    }
  }

  console.log(`\nDone. ${businesses.length} businesses, ${relCount} relationships.`);
  console.log(`Shared password for all demo logins: ${SHARED_PASSWORD}`);
  console.log("Logins:");
  for (const b of businesses) console.log(`  ${b.email}  (${b.def.trade})`);

  await pool.end();
}

main().catch((e) => {
  console.error("SEED FAILED:", e.code || "", e.message, "\n", e.stack);
  process.exit(1);
});
