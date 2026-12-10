#!/usr/bin/env node
/**
 * saas-mor-payout-tax-kit (Node.js CLI — Zero Dependencies, Zero API Key, 100% Offline)
 * 5-Provider Net Payout Benchmark, Reverse-Price Solver, Offline CSV Tax Reconciler & Standard Webhooks Verifier.
 * License: MIT
 */
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";

const VERSION = "2.0.0";
const ZERO_DEC = new Set(["KRW", "JPY", "VND", "CLP"]);

const PROVIDERS = [
  { id: "polar_starter", name: "Polar.sh (4% + $0.40 MoR)", isMor: true, monthly: 0, basePct: 0.04, intlPct: 0.015, fixed: 0.40, payoutPct: 0.01, payoutFix: 2.0 },
  { id: "paddle", name: "Paddle Standard (5% + $0.50 MoR)", isMor: true, monthly: 0, basePct: 0.05, intlPct: 0.01, fixed: 0.50, payoutPct: 0.0, payoutFix: 0.0 },
  { id: "lemonsqueezy", name: "Lemon Squeezy (5% + $0.50 + Sub/Intl MoR)", isMor: true, monthly: 0, basePct: 0.055, intlPct: 0.015, fixed: 0.50, payoutPct: 0.01, payoutFix: 0.0 },
  { id: "stripe_tax", name: "Stripe Billing + Stripe Tax (Non-MoR)", isMor: false, monthly: 0, basePct: 0.036, intlPct: 0.025, fixed: 0.30, payoutPct: 0.0, payoutFix: 0.0 },
  { id: "gumroad", name: "Gumroad Direct (10% + $0.50 + Card MoR)", isMor: true, monthly: 0, basePct: 0.129, intlPct: 0.0, fixed: 0.80, payoutPct: 0.0, payoutFix: 0.0 },
];

const r2 = (n) => Math.round((n + Number.EPSILON) * 100) / 100;

export function compareProviders(price, sales = 50, crossBorder = true) {
  const gross = r2(price * sales);
  return PROVIDERS.map((p) => {
    const pct = p.basePct + (crossBorder ? p.intlPct : 0);
    const txFees = r2(sales * r2(price * pct + p.fixed));
    const prePayout = Math.max(0, r2(gross - txFees - p.monthly));
    const payoutFee = prePayout > 0 && crossBorder ? r2(prePayout * p.payoutPct + p.payoutFix) : 0;
    const net = Math.max(0, r2(prePayout - payoutFee));
    const drag = r2(gross - net);
    return {
      provider: p.name,
      is_mor: p.isMor,
      gross_usd: gross.toFixed(2),
      total_fee_drag_usd: drag.toFixed(2),
      effective_fee_pct: ((drag / gross) * 100).toFixed(2),
      net_payout_usd: net.toFixed(2),
    };
  });
}

export function reverseSolvePrice(targetNet, sales = 50, crossBorder = true) {
  const targetTotal = r2(targetNet * sales);
  return PROVIDERS.map((p) => {
    const pct = p.basePct + (crossBorder ? p.intlPct : 0);
    const payoutMult = crossBorder ? 1 - p.payoutPct : 1;
    const payoutFix = crossBorder ? p.payoutFix : 0;
    const preNeeded = (targetTotal + payoutFix) / payoutMult;
    const grossNeeded = (preNeeded + sales * p.fixed + p.monthly) / (1 - pct);
    return {
      provider: p.name,
      target_net_usd: targetNet.toFixed(2),
      required_list_price_usd: r2(grossNeeded / sales).toFixed(2),
    };
  });
}

export function reconcileCsvText(csvText) {
  const clean = csvText.replace(/^\uFEFF/, "").trim();
  const lines = clean.split(/\r?\n/).filter((l) => l.trim() !== "");
  const delim = (lines[0].match(/;/g) || []).length > (lines[0].match(/,/g) || []).length ? ";" : ",";
  const headers = lines[0].split(delim).map((h) => h.trim().toLowerCase());
  const totals = {};

  for (let i = 1; i < lines.length; i++) {
    const cols = lines[i].split(delim).map((c) => c.trim());
    const row = {};
    headers.forEach((h, idx) => (row[h] = cols[idx] ?? ""));
    const platform = row.platform || row.provider || "unknown";
    const isMor = /polar|paddle|lemon|gumroad|fastspring/i.test(platform);
    const cur = (row.currency || "USD").toUpperCase();
    const scale = ZERO_DEC.has(cur) ? 1 : 100;
    const pick = (centsKey, stdKey) =>
      row[centsKey] !== undefined && row[centsKey] !== ""
        ? r2(Number(row[centsKey]) / scale)
        : row[stdKey] !== undefined && row[stdKey] !== ""
        ? r2(Number(row[stdKey]))
        : 0;
    const rawGross = pick("amount_cents", "gross");
    const tax = pick("tax_amount_cents", "tax");
    const fee = pick("fee_cents", "fee");
    const net = pick("net_cents", "net");
    const isRefund = /refund|chargeback|dispute/i.test(row.status || "") || rawGross < 0;

    const b = (totals[cur] = totals[cur] || { gross: 0, refunds: 0, fees: 0, mor_vat: 0, seller_vat: 0, net: 0 });
    if (isRefund) {
      b.refunds = r2(b.refunds + Math.abs(rawGross));
      b.fees = r2(b.fees + Math.abs(fee));
    } else {
      b.gross = r2(b.gross + rawGross);
      b.fees = r2(b.fees + Math.abs(fee));
      if (isMor) b.mor_vat = r2(b.mor_vat + tax);
      else b.seller_vat = r2(b.seller_vat + tax);
    }
    b.net = r2(b.net + net);
  }
  return { rows_processed: lines.length - 1, delimiter: delim, totals_by_currency: totals };
}

export function verifyStandardWebhook(body, secret, id, ts, sigHeader) {
  const key = secret.startsWith("whsec_") ? Buffer.from(secret.slice(6), "base64") : Buffer.from(secret, "utf8");
  const expected = crypto.createHmac("sha256", key).update(`${id}.${ts}.${body}`, "utf8").digest("base64");
  const parts = sigHeader.split(/\s+/).filter((t) => t.startsWith("v1,")).map((t) => t.slice(3));
  return parts.some((p) => p.length === expected.length && crypto.timingSafeEqual(Buffer.from(p), Buffer.from(expected)));
}

function runSelfTest() {
  const cmp = compareProviders(29, 50, true);
  if (cmp.length !== 5) throw new Error("Expected 5 providers");
  const rev = reverseSolvePrice(25, 50, true);
  if (Number(rev[0].required_list_price_usd) <= 25) throw new Error("Reverse solver error");
  const csvSample = [
    "order_id,platform,status,currency,amount_cents,tax_amount_cents,fee_cents,net_cents",
    "1,Polar.sh,paid,USD,4900,931,269,4631",
    "2,Polar.sh,refund,USD,-4900,0,269,-5169",
    "3,Stripe,paid,KRW,49000,4900,1800,47200",
  ].join("\n");
  const rec = reconcileCsvText(csvSample);
  if (rec.totals_by_currency.USD.gross !== 49 || rec.totals_by_currency.KRW.gross !== 49000) {
    throw new Error("CSV reconciliation trap check failed");
  }
  const rawKey = Buffer.from("0123456789abcdef0123456789abcdef");
  const whsec = "whsec_" + rawKey.toString("base64");
  const body = '{"type":"order.paid"}';
  const sig = crypto.createHmac("sha256", rawKey).update("msg_1.1796900000." + body).digest("base64");
  if (!verifyStandardWebhook(body, whsec, "msg_1", "1796900000", `v1,${sig}`)) {
    throw new Error("Standard Webhooks HMAC check failed");
  }
  console.log(`[SELFTEST PASS] saas-mor-payout-tax-kit v${VERSION} (Node.js 100% offline engine, 0 API keys, 0 network calls)`);
}

const args = process.argv.slice(2);
if (import.meta.url === `file://${path.resolve(process.argv[1] || "")}`) {
  if (args.includes("--selftest")) {
    runSelfTest();
    process.exit(0);
  }
  const cmd = args[0] || "";
  if (cmd === "reverse") {
    const target = Number(args[1] || 25);
    const sales = Number(args[2] || 50);
    for (const r of reverseSolvePrice(target, sales, !args.includes("--domestic"))) {
      console.log(`${r.provider.padEnd(43)} | Required List Price: $${r.required_list_price_usd.padStart(7)}`);
    }
  } else if (cmd === "reconcile") {
    const fp = args[1];
    const res = reconcileCsvText(fs.readFileSync(fp, "utf8"));
    console.log(JSON.stringify(res, null, 2));
  } else if (cmd === "--help" || cmd === "-h" || cmd === "help") {
    console.log([
      `saas-mor-payout-tax-kit v${VERSION} — 100% Offline MIT Open-Source CLI (No API Key Required)`,
      "  node bin/mor-calc.mjs --selftest",
      "  node bin/mor-calc.mjs 29 50                  (Compare 5 billing stacks on $29 x 50 orders)",
      "  node bin/mor-calc.mjs reverse 25 50          (Solve list price for $25 net take-home)",
      "  node bin/mor-calc.mjs reconcile fixtures/sample-payout-orders.csv",
    ].join("\n"));
  } else {
    const price = Math.max(1, Number(args[0] || 29));
    const sales = Math.max(1, Number(args[1] || 50));
    const crossBorder = !args.includes("--domestic");
    console.log(`\n=== 5-Stack Net Payout Benchmark ($${price.toFixed(2)} x ${sales} orders, Cross-Border=${crossBorder}) ===`);
    for (const r of compareProviders(price, sales, crossBorder)) {
      console.log(`${r.provider.padEnd(43)} | Fee Drag: $${r.total_fee_drag_usd.padStart(7)} (${r.effective_fee_pct.padStart(5)}%) | Net: $${r.net_payout_usd.padStart(8)}`);
    }
  }
}
