#!/usr/bin/env node
const mysql = require('mysql2/promise');

const DB = { host: process.env.DB_HOST || 'localhost', user: process.env.DB_USER || 'root', password: process.env.DB_PASSWORD || '', database: process.env.DB_NAME || 'finflowdb' };

(async () => {
  const pool = mysql.createPool(DB);
  const conn = await pool.getConnection();
  try {
    const [rows] = await conn.query("CHECK TABLE profiles");
    console.log(rows);
  } catch (e) {
    console.error('ERR', e.message);
  } finally {
    try { conn.release(); } catch (_) {}
    await pool.end();
  }
})();
