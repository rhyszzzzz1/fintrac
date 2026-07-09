#!/usr/bin/env node
const mysql = require('mysql2/promise');
const bcrypt = require('bcryptjs');
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '..', '..', 'scripts', 'created_accounts_backend.json');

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
  database: process.env.DB_NAME || 'finflowdb',
  waitForConnections: true,
  connectionLimit: 5,
};

function newId() { return crypto.randomUUID(); }
function nameFromEmail(email) {
  const local = String(email).split('@')[0] || 'user';
  return local.replace(/[^a-zA-Z0-9]/g, ' ').replace(/\s+/g, ' ').trim();
}

(async () => {
  const pool = mysql.createPool(DB);
  const results = [];
  try {
    for (const email of emails) {
      process.stdout.write(`- Creating ${email} ... `);
      const conn = await pool.getConnection();
      try {
        const [existing] = await conn.execute('SELECT id FROM profiles WHERE email = ?', [email]);
        if (existing.length) {
          console.log('SKIP (exists)');
          results.push({ email, created: false, reason: 'exists' });
          conn.release();
          continue;
        }

        const id = newId();
        const name = nameFromEmail(email) || 'Demo User';
        const businessName = `${name} Demo Business`;
        const passwordHash = await bcrypt.hash(String(PASSWORD), 10);

        await conn.execute(
          `INSERT INTO profiles (id, name, email, password_hash, business_name, company_name)
           VALUES (?, ?, ?, ?, ?, ?)`,
          [id, name, email.toLowerCase().trim(), passwordHash, businessName, businessName]
        );

        await conn.execute(
          `INSERT INTO kyc_status (id, user_id, status, submitted_at)
           VALUES (?, ?, 'pending', NOW())`,
          [newId(), id]
        );

        await conn.execute(
          `INSERT INTO company_settings (id, user_id, company_name, currency, region)
           VALUES (?, ?, ?, 'NPR', 'Nepal')`,
          [newId(), id, businessName]
        );

        const vendorId = newId();
        await conn.execute(
          `INSERT INTO vendors (id, user_id, vendor_name, email)
           VALUES (?, ?, ?, ?)`,
          [vendorId, id, 'Default Supplier', 'supplier@demo.local']
        );

        const invId = newId();
        const sku = `WH-${id.slice(0, 8)}`;
        await conn.execute(
          `INSERT INTO inventory (id, user_id, product_name, sku, category, description, stock_quantity, purchase_price, selling_price, tax_rate, vendor_name, payment_type)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
          [invId, id, 'Default Warehouse Item', sku, 'warehouse', 'Auto-created warehouse placeholder', 0, 0.0, 0.0, 0, 'Default Supplier', 'cash']
        );

        console.log('OK');
        results.push({ email, created: true, id, name, businessName, vendorId, inventoryId: invId });
      } catch (e) {
        console.log('ERROR');
        results.push({ email, created: false, reason: e.message });
      } finally {
        try { conn.release(); } catch (_) { }
      }
    }
    fs.writeFileSync(OUT, JSON.stringify(results, null, 2), 'utf8');
    console.log(`\nWrote results to ${OUT}`);
  } catch (e) {
    console.error('Fatal:', e.message || e);
  } finally {
    try { await pool.end(); } catch (_) { }
  }
})();
