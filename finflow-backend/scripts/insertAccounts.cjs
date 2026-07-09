#!/usr/bin/env node
const mysql = require('mysql2/promise');
const bcrypt = require('bcryptjs');
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '..', '..', 'scripts', 'insert_accounts_results.json');

const emails = [
  'rhysmaharjan10@gmail.com',
  'rhysmaharjan123@gmail.com',
  'rhysmaharjan1@gmail.com',
  'rujapraja@gmail.com',
  'wisegirl0618@gmail.com',
];

const PASSWORD = '123456';

const DB = {
  host: process.env.DB_HOST || 'localhost',
  user: process.env.DB_USER || 'root',
  password: process.env.DB_PASSWORD || '',
  database: process.env.DB_NAME || 'finflow',
  waitForConnections: true,
  connectionLimit: 5,
};

function newId() { return crypto.randomUUID(); }
function nameFromEmail(email) { return String(email).split('@')[0].replace(/[^a-zA-Z0-9]/g, ' ').trim() || 'User'; }

(async () => {
  const pool = mysql.createPool(DB);
  const results = [];
  try {
    const conn = await pool.getConnection();
    try {
      // quick table existence check
      const [tables] = await conn.query("SHOW TABLES LIKE 'profiles'");
      if (!tables.length) {
        throw new Error("profiles table not found in database. Aborting.");
      }
    } finally { conn.release(); }

    for (const email of emails) {
      const conn2 = await pool.getConnection();
      try {
        const normalEmail = String(email).toLowerCase().trim();
        const [existing] = await conn2.execute('SELECT id FROM profiles WHERE email = ?', [normalEmail]);
        if (existing.length) {
          results.push({ email: normalEmail, created: false, reason: 'exists' });
          console.log(email, 'exists — skipped');
          conn2.release();
          continue;
        }

        const id = newId();
        const name = nameFromEmail(email);
        const businessName = `${name} Demo Business`;
        const passwordHash = await bcrypt.hash(String(PASSWORD), 10);

        await conn2.execute(
          `INSERT INTO profiles (id, name, email, password_hash, business_name, company_name, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, NOW(), NOW())`,
          [id, name, normalEmail, passwordHash, businessName, businessName]
        );

        // kyc_status (if table exists)
        try {
          await conn2.execute('INSERT INTO kyc_status (id, user_id, status, submitted_at, created_at, updated_at) VALUES (?, ?, ?, NOW(), NOW(), NOW())', [newId(), id, 'pending']);
        } catch (_) { }

        // company_settings
        try {
          await conn2.execute('INSERT INTO company_settings (id, user_id, company_name, currency, region) VALUES (?, ?, ?, ?, ?)', [newId(), id, businessName, 'NPR', 'Nepal']);
        } catch (_) { }

        // default vendor
        try {
          const vendorId = newId();
          await conn2.execute('INSERT INTO vendors (id, user_id, vendor_name, email, created_at, updated_at) VALUES (?, ?, ?, ?, NOW(), NOW())', [vendorId, id, 'Default Supplier', 'supplier@demo.local']);
        } catch (_) { }

        // default warehouse
        try {
          const whId = newId();
          await conn2.execute('INSERT INTO warehouses (id, user_id, name, created_at, updated_at) VALUES (?, ?, ?, NOW(), NOW())', [whId, id, 'Main Warehouse']);
        } catch (_) { }

        // inventory placeholder
        try {
          const invId = newId();
          const sku = `WH-${id.slice(0,8)}`;
          await conn2.execute('INSERT INTO inventory (id, user_id, product_name, sku, category, description, stock_quantity, purchase_price, selling_price, tax_rate, vendor_name, payment_type, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NOW(), NOW())', [invId, id, 'Default Warehouse Item', sku, 'warehouse', 'Auto-created placeholder', 0, 0.0, 0.0, 0, 'Default Supplier', 'cash']);
        } catch (_) { }

        results.push({ email: normalEmail, created: true, id });
        console.log(email, 'created');
      } catch (e) {
        console.error(email, 'ERROR:', e.message);
        results.push({ email, created: false, reason: e.message });
      } finally {
        try { conn2.release(); } catch (_) { }
      }
    }

    fs.writeFileSync(OUT, JSON.stringify(results, null, 2), 'utf8');
    console.log('\nWrote results to', OUT);
  } catch (e) {
    console.error('Fatal:', e.message);
  } finally {
    try { await pool.end(); } catch (_) { }
  }
})();
