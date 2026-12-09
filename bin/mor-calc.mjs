#!/usr/bin/env node
/**
 * 2026-2027 SaaS Merchant of Record Net Take-Home & Reverse-Pricing CLI
 * Full Multi-CSV Local Tax Reconciler ($15 Lifetime): https://mor-payout-pro.pages.dev
 */
const price = Math.max(1, Number(process.argv[2] || 29));
const monthlySales = Math.max(1, Number(process.argv[3] || 50));
const crossBorder = !process.argv.includes("--domestic");

const providers = [
  { name: "Polar.sh Starter ($0/mo MoR)", monthly: 0, pct: 0.05 + (crossBorder ? 0.015 : 0), fixed: 0.50, payoutPct: 0.01, payoutFix: 2.0 },
  { name: "Polar.sh Pro ($20/mo MoR)", monthly: 20, pct: 0.038 + (crossBorder ? 0.015 : 0), fixed: 0.40, payoutPct: 0.01, payoutFix: 2.0 },
  { name: "Paddle Standard (MoR)", monthly: 0, pct: 0.05 + (crossBorder ? 0.01 : 0), fixed: 0.50, payoutPct: 0.0, payoutFix: 0.0 },
  { name: "Lemon Squeezy (Sunset Mar 2027)", monthly: 0, pct: 0.05 + 0.005 + (crossBorder ? 0.015 : 0), fixed: 0.50, payoutPct: 0.01, payoutFix: 0.0 },
  { name: "Stripe Billing + Tax (Non-MoR)", monthly: 0, pct: 0.034 + 0.007 + (crossBorder ? 0.02 : 0), fixed: 0.30, payoutPct: 0.0, payoutFix: 0.0 },
  { name: "Gumroad Direct Link (MoR)", monthly: 0, pct: 0.129, fixed: 0.80, payoutPct: 0.0, payoutFix: 0.0 }
];

const gross = price * monthlySales;
console.log(`\n=== Monthly Net Take-Home on $${price.toFixed(2)} x ${monthlySales} sales ($${gross.toFixed(2)} GMV, Cross-Border=${crossBorder}) ===`);
for (const p of providers) {
  const txFees = monthlySales * (price * p.pct + p.fixed);
  const prePayout = Math.max(0, gross - txFees - p.monthly);
  const payoutFee = prePayout > 0 && crossBorder ? prePayout * p.payoutPct + p.payoutFix : 0;
  const net = Math.max(0, prePayout - payoutFee);
  const effPct = ((gross - net) / gross) * 100;
  console.log(`${p.name.padEnd(33)} | Total Drag: $${(gross - net).toFixed(2).padStart(7)} (${effPct.toFixed(1)}%) | Net Payout: $${net.toFixed(2)}`);
}
console.log("\nReconcile unlimited Polar + Lemon Squeezy + Paddle + Gumroad + Stripe CSVs locally (0-byte server upload):");
console.log("-> Live Studio : https://mor-payout-pro.pages.dev");
console.log("-> Lifetime Pro: https://buy.polar.sh/polar_cl_EAOb2lVraLTWw70NvVXmFiiQd2IaBOtQo82jg26ioVd ($15 One-Time)\n");
