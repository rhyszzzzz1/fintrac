#!/usr/bin/env node
const mysql = require('mysql2/promise');
const crypto = require('crypto');

const DB = { host: process.env.DB_HOST || 'localhost', user: process.env.DB_USER || 'root', password: process.env.DB_PASSWORD || '', database: process.env.DB_NAME || 'finflowdb' };

(async () => {
  const pool = mysql.createPool(DB);
  const conn = await pool.getConnection();
  try {
    const id = crypto.randomUUID();
    await conn.execute('INSERT INTO profiles (id, name, email, password_hash) VALUES (?, ?, ?, ?)', [id, 'x test', `x${id}@example.test`, 'hash']);
    console.log('Insert OK');
  } catch (e) {
    console.error('INSERT ERROR:', e.message);
  } finally {
    try { conn.release(); } catch (_) {}
    await pool.end();
  }
})();
