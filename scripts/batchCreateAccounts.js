#!/usr/bin/env node
const fs = require('fs');
const path = require('path');

const BACKEND = process.env.BACKEND_URL || 'http://localhost:5000';
const OUT = path.join(__dirname, 'pending_signups.json');

const emails = [
  'rhysmaharjan10@gmail.com',
  'rhysmaharjan123@gmail.com',
  'rhysmaharjan1@gmail.com',
  'rujapraja@gmail.com',
  'wisegirl0618@gmail.com',
];

const PASSWORD = '123456';

function nameFromEmail(email) {
  const local = String(email).split('@')[0] || 'user';
  return local.replace(/[^a-zA-Z0-9]/g, ' ').replace(/\s+/g, ' ').trim();
}

async function signup(email) {
  const name = nameFromEmail(email) || 'Demo User';
  const businessName = `${name} Demo Business`;

  try {
    const res = await fetch(`${BACKEND}/api/auth/signup`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, email, password: PASSWORD, businessName }),
    });
    const data = await res.json().catch(() => ({}));
    return { ok: res.ok, status: res.status, data };
  } catch (err) {
    return { ok: false, status: 0, data: { message: err.message } };
  }
}

async function main() {
  if (typeof fetch === 'undefined') {
    console.error('This script requires Node 18+ (global fetch).');
    process.exit(1);
  }

  const results = [];

  console.log(`Submitting ${emails.length} signup requests to ${BACKEND}`);

  for (const email of emails) {
    process.stdout.write(`- ${email} ... `);
    // eslint-disable-next-line no-await-in-loop
    const r = await signup(email);
    if (r.ok) {
      const msg = r.data && r.data.message ? r.data.message : 'OK';
      console.log(`OK (${r.status}) - ${msg}`);
    } else {
      const errMsg = r.data && r.data.message ? r.data.message : 'Error';
      console.log(`FAIL (${r.status}) - ${errMsg}`);
    }
    results.push({ email, status: r.status, ok: r.ok, response: r.data });
  }

  fs.writeFileSync(OUT, JSON.stringify(results, null, 2), 'utf8');
  console.log(`\nWrote pending signup results to ${OUT}`);
  console.log('Open that file to see which accounts require OTP verification.');
  console.log('Next: provide OTPs and we can verify them (I can help run verification commands).');
}

main().catch((e) => {
  console.error('Fatal:', e.message || e);
  process.exit(1);
});
