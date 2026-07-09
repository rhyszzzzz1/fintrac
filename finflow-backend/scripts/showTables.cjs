#!/usr/bin/env node
const mysql = require('mysql2/promise');

const DB = {
  host: process.env.DB_HOST || 'localhost',
  user: process.env.DB_USER || 'root',
  password: process.env.DB_PASSWORD || '',
  database: process.env.DB_NAME || 'finflowdb',
};

(async () => {
  try {
    const pool = mysql.createPool(DB);
    const conn = await pool.getConnection();
    const [rows] = await conn.query('SHOW TABLES');
    console.log('Tables in', DB.database);
    console.log(rows);
    conn.release();
    await pool.end();
  } catch (e) {
    console.error('Error:', e.message);
    process.exit(1);
  }
})();
