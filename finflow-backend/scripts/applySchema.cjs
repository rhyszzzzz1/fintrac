#!/usr/bin/env node
const fs = require('fs');
const path = require('path');
const mysql = require('mysql2/promise');

const schemaPath = path.join(__dirname, '..', '..', 'finflowdb_schema.sql');

const DB = {
  host: process.env.DB_HOST || 'localhost',
  user: process.env.DB_USER || 'root',
  password: process.env.DB_PASSWORD || '',
  multipleStatements: true,
};

(async () => {
  const sql = fs.readFileSync(schemaPath, 'utf8');
  const pool = mysql.createPool(DB);
  const conn = await pool.getConnection();
  try {
    await conn.query(sql);
    console.log(`Applied schema from ${schemaPath}`);
  } catch (e) {
    console.error('Schema apply failed:', e.message);
    process.exitCode = 1;
  } finally {
    try { conn.release(); } catch (_) {}
    await pool.end();
  }
})();
