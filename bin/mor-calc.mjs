#!/usr/bin/env node
/**
 * 2026-2027 SaaS Merchant of Record Net Take-Home & Reverse-Pricing CLI
 * Full Multi-CSV Local Tax Reconciler ($15 Lifetime): https://mor-payout-pro.pages.dev
 */
const price = Number(process.argv[2] || 15);
const crossBorder = !process.argv.includes("--domestic");

const providers = [
  { name: "Polar.sh (MoR)", pct: 0.04 + (crossBorder ? 0.015 : 0), fixed: 0.40 },
  { name: "Paddle (MoR)", pct: 0.05 + (crossBorder ? 0.015 : 0), fixed: 0.50 },
  { name: "Lemon Squeezy (Legacy MoR)", pct: 0.05 + (crossBorder ? 0.015 : 0), fixed: 0.50 },
  { name: "Stripe Billing + Tax + Invoicing", pct: 0.029 + 0.007 + 0.005 + (crossBorder ? 0.015 : 0), fixed: 0.30 },
  { name: "Gumroad (Direct Link)", pct: 0.10 + 0.029, fixed: 0.50 + 0.30 }
];

console.log(`\n=== Net Payout Benchmark on $${price.toFixed(2)} Ticket (Cross-Border=${crossBorder}) ===`);
for (const p of providers) {
  const fee = price * p.pct + p.fixed;
  const net = Math.max(0, price - fee);
  console.log(`${p.name.padEnd(34)} | Fee: $${fee.toFixed(2)} (${((fee / price) * 100).toFixed(1)}%) | Net: $${net.toFixed(2)}`);
}
console.log("\nReconcile unlimited Polar + Lemon Squeezy + Gumroad + Stripe CSVs locally (100% browser-side):");
console.log("-> Live Studio : https://mor-payout-pro.pages.dev");
console.log("-> Lifetime Pro: https://buy.polar.sh/polar_cl_EAOb2lVraLTWw70NvVXmFiiQd2IaBOtQo82jg26ioVd ($15 One-Time)\n");
