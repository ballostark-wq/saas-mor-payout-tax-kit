#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mor_toolkit.py — 100% Offline, Zero-API-Key, Zero-Dependency Open-Source CLI & Library
for SaaS Merchant of Record (MoR) Payout Benchmarking, Reverse-Price Solving,
Local Payout CSV Tax Reconciliation, and Stateless Webhook Signature Verification.

Supported Providers: Polar.sh, Lemon Squeezy, Paddle, Gumroad, Stripe Billing + Stripe Tax.
License: MIT (0 bytes telemetry, 100% Python 3 Standard Library)
"""

from __future__ import annotations

import argparse
import base64
import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import hashlib
import hmac
import io
import json
from pathlib import Path
import re
import sys
import unittest
from typing import Any, Dict, List, Optional, Tuple

VERSION = "2.0.0"
ZERO_DECIMAL_CURRENCIES = {"KRW", "JPY", "VND", "CLP", "BIF", "DJF", "GNF", "KMF", "MGA", "PYG", "RWF", "UGX", "VUV", "XAF", "XOF", "XPF"}
FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")

PROVIDERS: List[Dict[str, Any]] = [
    {
        "id": "polar_starter",
        "name": "Polar.sh (4% + $0.40 MoR)",
        "is_mor": True,
        "monthly_usd": Decimal("0.00"),
        "base_pct": Decimal("0.040"),
        "intl_pct": Decimal("0.015"),
        "fixed_usd": Decimal("0.40"),
        "payout_pct": Decimal("0.010"),
        "payout_fixed_usd": Decimal("2.00"),
    },
    {
        "id": "paddle",
        "name": "Paddle Standard (5% + $0.50 MoR)",
        "is_mor": True,
        "monthly_usd": Decimal("0.00"),
        "base_pct": Decimal("0.050"),
        "intl_pct": Decimal("0.010"),
        "fixed_usd": Decimal("0.50"),
        "payout_pct": Decimal("0.000"),
        "payout_fixed_usd": Decimal("0.00"),
    },
    {
        "id": "lemonsqueezy",
        "name": "Lemon Squeezy (5% + $0.50 + Sub/Intl MoR)",
        "is_mor": True,
        "monthly_usd": Decimal("0.00"),
        "base_pct": Decimal("0.055"),
        "intl_pct": Decimal("0.015"),
        "fixed_usd": Decimal("0.50"),
        "payout_pct": Decimal("0.010"),
        "payout_fixed_usd": Decimal("0.00"),
    },
    {
        "id": "stripe_tax",
        "name": "Stripe Billing + Stripe Tax (Non-MoR)",
        "is_mor": False,
        "monthly_usd": Decimal("0.00"),
        "base_pct": Decimal("0.036"),
        "intl_pct": Decimal("0.025"),
        "fixed_usd": Decimal("0.30"),
        "payout_pct": Decimal("0.000"),
        "payout_fixed_usd": Decimal("0.00"),
    },
    {
        "id": "gumroad",
        "name": "Gumroad Direct (10% + $0.50 + Card MoR)",
        "is_mor": True,
        "monthly_usd": Decimal("0.00"),
        "base_pct": Decimal("0.129"),
        "intl_pct": Decimal("0.000"),
        "fixed_usd": Decimal("0.80"),
        "payout_pct": Decimal("0.000"),
        "payout_fixed_usd": Decimal("0.00"),
    },
]


def d_dec(val: Any, default: str = "0") -> Decimal:
    if val is None or val == "":
        return Decimal(default)
    if isinstance(val, Decimal):
        return val
    s = str(val).strip()
    # Handle European formatted numbers like "1.200,50" when comma is decimal separator
    if "," in s and "." in s and s.rfind(",") > s.rfind("."):
        s = s.replace(".", "").replace(",", ".")
    elif "," in s and "." not in s and re.match(r"^-?\d+,\d{1,2}$", s):
        s = s.replace(",", ".")
    else:
        s = s.replace(",", "")
    s = re.sub(r"^[$€£₩]", "", s)
    try:
        return Decimal(s)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Invalid numeric amount: {val!r}") from exc


def round2(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def compare_providers(price_usd: Decimal, monthly_sales: int = 50, cross_border: bool = True, vat_rate_pct: Decimal = Decimal("0")) -> List[Dict[str, Any]]:
    """
    Computes exact net take-home payout across all 5 billing stacks locally offline.
    If vat_rate_pct > 0, assumes tax-exclusive pricing where tax is collected & remitted
    (note: percentage fees on some processors apply to tax-inclusive total).
    """
    price = round2(price_usd)
    sales = max(1, int(monthly_sales))
    vat_mult = Decimal("1") + (vat_rate_pct / Decimal("100"))
    gross_ex_vat = round2(price * Decimal(sales))
    charged_total = round2(gross_ex_vat * vat_mult)
    vat_total = round2(charged_total - gross_ex_vat)

    rows: List[Dict[str, Any]] = []
    for p in PROVIDERS:
        pct = p["base_pct"] + (p["intl_pct"] if cross_border else Decimal("0"))
        per_tx_fee = round2((price * vat_mult) * pct + p["fixed_usd"])
        tx_fees = round2(per_tx_fee * Decimal(sales))
        pre_payout = max(Decimal("0.00"), round2(gross_ex_vat - tx_fees - p["monthly_usd"]))
        payout_fee = round2(pre_payout * p["payout_pct"] + p["payout_fixed_usd"]) if (pre_payout > Decimal("0") and cross_border) else Decimal("0.00")
        net_payout = max(Decimal("0.00"), round2(pre_payout - payout_fee))
        total_drag = round2(gross_ex_vat - net_payout)
        eff_pct = round2((total_drag / gross_ex_vat) * Decimal("100")) if gross_ex_vat > 0 else Decimal("0.00")
        rows.append({
            "provider_id": p["id"],
            "provider": p["name"],
            "is_mor": p["is_mor"],
            "gross_ex_vat_usd": str(gross_ex_vat),
            "vat_collected_usd": str(vat_total),
            "transaction_fees_usd": str(tx_fees),
            "payout_fx_fees_usd": str(payout_fee),
            "total_fee_drag_usd": str(total_drag),
            "effective_fee_pct": str(eff_pct),
            "net_payout_usd": str(net_payout),
        })
    return rows


def reverse_solve_price(target_net_per_sale_usd: Decimal, monthly_sales: int = 50, cross_border: bool = True) -> List[Dict[str, Any]]:
    """
    Solves the exact list price required on each provider so that the founder takes home
    at least `target_net_per_sale_usd` per order after platform, international, and payout fees.
    """
    target_total = round2(target_net_per_sale_usd * Decimal(max(1, monthly_sales)))
    results: List[Dict[str, Any]] = []
    for p in PROVIDERS:
        pct = p["base_pct"] + (p["intl_pct"] if cross_border else Decimal("0"))
        payout_mult = (Decimal("1") - p["payout_pct"]) if cross_border else Decimal("1")
        payout_fix = p["payout_fixed_usd"] if cross_border else Decimal("0")
        # Solve: ((S * P * (1 - pct) - S * fixed - monthly) * payout_mult - payout_fix) = target_total
        pre_payout_needed = (target_total + payout_fix) / payout_mult
        gross_needed = (pre_payout_needed + Decimal(monthly_sales) * p["fixed_usd"] + p["monthly_usd"]) / (Decimal("1") - pct)
        unit_price = round2(gross_needed / Decimal(max(1, monthly_sales)))
        results.append({
            "provider_id": p["id"],
            "provider": p["name"],
            "target_net_per_sale_usd": str(round2(target_net_per_sale_usd)),
            "required_list_price_usd": str(unit_price),
        })
    return results


def sanitize_csv_cell(val: str) -> str:
    s = str(val or "")
    if s.lstrip().startswith(FORMULA_PREFIXES):
        # Preserve negative numbers like "-15.00", block formulas like "-cmd" or "=SUM"
        if not re.match(r"^-[0-9]+(?:\.[0-9]+)?$", s.strip()):
            return "'" + s
    return s


def reconcile_payout_csv(csv_text: str) -> Tuple[Dict[str, Any], List[Dict[str, str]]]:
    """
    Offline local payout/order CSV normalizer & tax reconciler.
    Handles:
      - Comma `,` and European semicolon `;` CSV delimiters
      - Minor-unit (`_cents`) columns with zero-decimal (`KRW`/`JPY`) 100x protection
      - Negative refund rows & chargeback dispute fees ($15/$20)
      - Separation of MoR platform-remitted VAT vs. Direct Stripe seller VAT liability
      - CSV formula injection neutralization
    """
    raw = csv_text.lstrip("\ufeff").strip()
    if not raw:
        raise ValueError("CSV input is empty")
    first_line = raw.splitlines()[0]
    delimiter = ";" if first_line.count(";") > first_line.count(",") else ","

    reader = csv.DictReader(io.StringIO(raw), delimiter=delimiter)
    normalized_rows: List[Dict[str, str]] = []
    totals_by_currency: Dict[str, Dict[str, Decimal]] = {}

    for idx, row in enumerate(reader, start=1):
        lmap = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
        platform = lmap.get("platform") or lmap.get("provider") or ("polar" if "polar_fee" in lmap else "unknown")
        p_low = platform.lower()
        is_mor = any(tok in p_low for tok in ("polar", "paddle", "lemon", "gumroad", "fastspring"))
        currency = (lmap.get("currency") or "USD").upper()
        is_zero_dec = currency in ZERO_DECIMAL_CURRENCIES
        scale = Decimal("1") if is_zero_dec else Decimal("100")

        def pick_amount(std_keys: Tuple[str, ...], cents_keys: Tuple[str, ...]) -> Decimal:
            for ck in cents_keys:
                if ck in lmap and lmap[ck] != "":
                    return round2(d_dec(lmap[ck]) / scale)
            for sk in std_keys:
                if sk in lmap and lmap[sk] != "":
                    return round2(d_dec(lmap[sk]))
            return Decimal("0.00")

        raw_gross = pick_amount(("gross", "amount", "subtotal", "total"), ("amount_cents", "gross_cents"))
        tax_amt = pick_amount(("tax", "vat", "tax_amount"), ("tax_amount_cents", "vat_cents"))
        fee_amt = pick_amount(("fee", "platform_fee", "processing_fee"), ("fee_cents", "platform_fee_cents"))
        has_explicit_net = any(k in lmap and lmap[k] != "" for k in ("net", "payout", "net_amount", "net_cents", "net_amount_cents"))
        net_amt = pick_amount(("net", "payout", "net_amount"), ("net_cents", "net_amount_cents"))

        status = (lmap.get("status") or lmap.get("type") or "paid").lower()
        is_refund = "refund" in status or "chargeback" in status or "dispute" in status or raw_gross < Decimal("0")

        if is_refund:
            gross_clean = Decimal("0.00")
            refund_clean = abs(raw_gross)
            if not has_explicit_net:
                net_amt = round2(-refund_clean - abs(fee_amt))
            implied_fee = round2(gross_clean - tax_amt - refund_clean - net_amt)
            if implied_fee < Decimal("0"):
                implied_fee = abs(fee_amt)
        else:
            gross_clean = raw_gross
            refund_clean = Decimal("0.00")
            if not has_explicit_net:
                net_amt = round2(gross_clean - fee_amt)
            implied_fee = round2(gross_clean - net_amt) if fee_amt == Decimal("0.00") else abs(fee_amt)

        mor_vat = tax_amt if (is_mor and not is_refund) else Decimal("0.00")
        seller_vat = tax_amt if (not is_mor and not is_refund) else Decimal("0.00")

        bucket = totals_by_currency.setdefault(currency, {
            "gross": Decimal("0.00"),
            "refunds": Decimal("0.00"),
            "fees_and_disputes": Decimal("0.00"),
            "mor_remitted_vat": Decimal("0.00"),
            "seller_direct_vat_liability": Decimal("0.00"),
            "net_payout": Decimal("0.00"),
        })
        bucket["gross"] = round2(bucket["gross"] + gross_clean)
        bucket["refunds"] = round2(bucket["refunds"] + refund_clean)
        bucket["fees_and_disputes"] = round2(bucket["fees_and_disputes"] + implied_fee)
        bucket["mor_remitted_vat"] = round2(bucket["mor_remitted_vat"] + mor_vat)
        bucket["seller_direct_vat_liability"] = round2(bucket["seller_direct_vat_liability"] + seller_vat)
        bucket["net_payout"] = round2(bucket["net_payout"] + net_amt)

        order_id = sanitize_csv_cell(lmap.get("order_id") or lmap.get("id") or f"ROW-{idx}")
        customer_note = sanitize_csv_cell(lmap.get("customer") or lmap.get("description") or "")

        normalized_rows.append({
            "order_id": order_id,
            "platform": sanitize_csv_cell(platform),
            "tax_regime": "MOR_ZERO_RATE_EXPORT" if is_mor else "SELLER_DIRECT_TAX",
            "status": status,
            "currency": currency,
            "gross": str(gross_clean),
            "refund": str(refund_clean),
            "fee_and_dispute": str(implied_fee),
            "mor_remitted_vat": str(mor_vat),
            "seller_vat_liability": str(seller_vat),
            "net_payout": str(net_amt),
            "customer_note": customer_note,
        })

    summary = {
        "rows_processed": len(normalized_rows),
        "delimiter_detected": delimiter,
        "totals_by_currency": {
            cur: {k: str(v) for k, v in vals.items()} for cur, vals in totals_by_currency.items()
        },
    }
    return summary, normalized_rows


def verify_standard_webhook(payload_body: str, secret: str, msg_id: str, timestamp: str, signature_header: str) -> bool:
    """
    Offline Standard Webhooks (Polar.sh / Svix) HMAC-SHA256 signature verifier.
    Secret may be plain string, `whsec_<base64>`, or `polar_whs_<raw>`.
    """
    if secret.startswith("whsec_"):
        key_bytes = base64.b64decode(secret[len("whsec_"):])
    else:
        key_bytes = secret.encode("utf-8")
    signed_content = f"{msg_id}.{timestamp}.{payload_body}".encode("utf-8")
    expected_b64 = base64.b64encode(hmac.new(key_bytes, signed_content, hashlib.sha256).digest()).decode("ascii")
    candidates = [tok.split(",", 1)[1].strip() for tok in signature_header.split() if tok.startswith("v1,")]
    if not candidates and signature_header.startswith("v1,"):
        candidates = [signature_header[3:].strip()]
    return any(hmac.compare_digest(expected_b64, c) for c in candidates)


# ================= BUILT-IN OFFLINE SELF-TESTS =================
class MorToolkitSelfTests(unittest.TestCase):
    def test_01_compare_and_reverse_solver(self) -> None:
        rows = compare_providers(Decimal("29.00"), monthly_sales=50, cross_border=True)
        self.assertEqual(len(rows), 5)
        polar = next(r for r in rows if r["provider_id"] == "polar_starter")
        gumroad = next(r for r in rows if r["provider_id"] == "gumroad")
        self.assertGreater(Decimal(polar["net_payout_usd"]), Decimal(gumroad["net_payout_usd"]))

        rev = reverse_solve_price(Decimal("25.00"), monthly_sales=50, cross_border=True)
        self.assertEqual(len(rev), 5)
        for item in rev:
            self.assertGreater(Decimal(item["required_list_price_usd"]), Decimal("25.00"))

    def test_02_reconcile_csv_traps_krw_refund_chargeback_formula_injection(self) -> None:
        sample_csv = "\n".join([
            "order_id,platform,status,currency,amount_cents,tax_amount_cents,fee_cents,net_cents,customer",
            "ORD-1,Polar.sh,paid,USD,4900,931,269,4631,Acme GmbH",
            "ORD-2,Polar.sh,refund,USD,-4900,0,269,-5169,Refunded Buyer",
            "ORD-3,Stripe,chargeback,USD,-4900,0,1769,-6669,=CMD|' /C calc'!A0",
            "ORD-4,Stripe,paid,KRW,49000,4900,1800,47200,Seoul Dev",
        ])
        summary, norm = reconcile_payout_csv(sample_csv)
        self.assertEqual(summary["rows_processed"], 4)
        usd = summary["totals_by_currency"]["USD"]
        # Gross USD must be 49.00 (refunds NOT inflating gross!)
        self.assertEqual(usd["gross"], "49.00")
        self.assertEqual(usd["refunds"], "98.00")
        self.assertEqual(usd["mor_remitted_vat"], "9.31")
        # KRW zero-decimal must be 49000.00 (NOT 490.00!) and seller VAT liability separated
        krw = summary["totals_by_currency"]["KRW"]
        self.assertEqual(krw["gross"], "49000.00")
        self.assertEqual(krw["seller_direct_vat_liability"], "4900.00")
        # CSV formula injection neutralized
        self.assertTrue(norm[2]["customer_note"].startswith("'=CMD"))

    def test_03_standard_webhooks_signature_verifier(self) -> None:
        raw_key = b"test_secret_key_bytes_32_length!"
        secret = "whsec_" + base64.b64encode(raw_key).decode("ascii")
        body = '{"type":"order.paid","data":{"id":"ord_123","amount":1500}}'
        msg_id = "msg_2abc999"
        ts = "1796900000"
        sig = base64.b64encode(hmac.new(raw_key, f"{msg_id}.{ts}.{body}".encode("utf-8"), hashlib.sha256).digest()).decode("ascii")
        self.assertTrue(verify_standard_webhook(body, secret, msg_id, ts, f"v1,{sig}"))
        self.assertFalse(verify_standard_webhook(body + "x", secret, msg_id, ts, f"v1,{sig}"))


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mor_toolkit.py",
        description="100% Offline, Zero-API-Key SaaS MoR Payout Calculator, Reverse-Pricer & Local CSV Tax Reconciler",
    )
    parser.add_argument("--selftest", action="store_true", help="Run offline unit tests (0 API keys, 0 network)")
    parser.add_argument("--version", action="version", version=f"saas-mor-payout-tax-kit {VERSION}")

    sub = parser.add_subparsers(dest="command")

    p_cmp = sub.add_parser("compare", help="Compare net payout across Polar, Paddle, Lemon Squeezy, Stripe Tax & Gumroad")
    p_cmp.add_argument("--price", type=str, default="29.00", help="Unit price in USD (default: 29.00)")
    p_cmp.add_argument("--sales", type=int, default=50, help="Monthly order count (default: 50)")
    p_cmp.add_argument("--domestic", action="store_true", help="Assume domestic cards & same-currency payout (no FX drag)")
    p_cmp.add_argument("--vat", type=str, default="0", help="Buyer VAT/GST rate %% for fee-on-tax sensitivity (default: 0)")
    p_cmp.add_argument("--json", action="store_true", help="Emit JSON output")

    p_rev = sub.add_parser("reverse", help="Solve required list price to hit a target net take-home per sale")
    p_rev.add_argument("--target-net", type=str, required=True, help="Target net payout per order in USD (e.g. 25.00)")
    p_rev.add_argument("--sales", type=int, default=50, help="Monthly order count (default: 50)")
    p_rev.add_argument("--domestic", action="store_true", help="Assume domestic cards & same-currency payout")
    p_rev.add_argument("--json", action="store_true", help="Emit JSON output")

    p_rec = sub.add_parser("reconcile", help="Normalize & reconcile local payout CSV offline (Polar/Paddle/LS/Gumroad/Stripe)")
    p_rec.add_argument("input", help="Input CSV file path")
    p_rec.add_argument("-o", "--out", default="", help="Optional output path for normalized UTF-8 BOM Excel CSV")
    p_rec.add_argument("--json", action="store_true", help="Emit JSON reconciliation report")

    p_wh = sub.add_parser("verify-webhook", help="Verify Standard Webhooks (Polar/Svix) HMAC-SHA256 signature offline")
    p_wh.add_argument("--secret", required=True, help="Webhook secret (whsec_... or raw secret)")
    p_wh.add_argument("--id", required=True, help="webhook-id header")
    p_wh.add_argument("--timestamp", required=True, help="webhook-timestamp header")
    p_wh.add_argument("--signature", required=True, help="webhook-signature header (e.g. v1,...)")
    p_wh.add_argument("--body-file", required=True, help="Path to raw JSON webhook body file")

    args = parser.parse_args(argv)

    if args.selftest:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(MorToolkitSelfTests)
        res = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
        return 0 if res.wasSuccessful() else 1

    if not args.command:
        parser.print_help()
        return 0

    if args.command == "compare":
        rows = compare_providers(d_dec(args.price), args.sales, cross_border=not args.domestic, vat_rate_pct=d_dec(args.vat))
        if args.json:
            print(json.dumps(rows, indent=2))
        else:
            print(f"\n=== 5-Stack Net Payout Benchmark (${args.price} x {args.sales} orders, Cross-Border={not args.domestic}, VAT={args.vat}%) ===")
            for r in rows:
                print(f"{r['provider']:<43} | Fee Drag: ${r['total_fee_drag_usd']:>7} ({r['effective_fee_pct']:>5}%) | Net: ${r['net_payout_usd']:>8}")
        return 0

    if args.command == "reverse":
        rows = reverse_solve_price(d_dec(args.target_net), args.sales, cross_border=not args.domestic)
        if args.json:
            print(json.dumps(rows, indent=2))
        else:
            print(f"\n=== Reverse List-Price Solver (Target Net Take-Home = ${args.target_net}/order @ {args.sales} orders/mo) ===")
            for r in rows:
                print(f"{r['provider']:<43} | Required List Price: ${r['required_list_price_usd']:>7}")
        return 0

    if args.command == "reconcile":
        in_p = Path(args.input)
        if not in_p.is_file():
            print(f"Error: CSV file not found: {in_p}", file=sys.stderr)
            return 1
        summary, norm_rows = reconcile_payout_csv(in_p.read_text(encoding="utf-8-sig"))
        if args.out and norm_rows:
            out_p = Path(args.out)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            buf = io.StringIO()
            writer = csv.DictWriter(buf, fieldnames=list(norm_rows[0].keys()))
            writer.writeheader()
            writer.writerows(norm_rows)
            out_p.write_bytes(b"\xef\xbb\xbf" + buf.getvalue().encode("utf-8"))
        if args.json:
            print(json.dumps(summary, indent=2))
        else:
            print(f"[OFFLINE CSV RECONCILIATION PASS] Processed {summary['rows_processed']} rows (delimiter='{summary['delimiter_detected']}')")
            for cur, vals in summary["totals_by_currency"].items():
                print(f"  [{cur}] Gross={vals['gross']} | Refunds={vals['refunds']} | Fees/Disputes={vals['fees_and_disputes']} | MoR_VAT={vals['mor_remitted_vat']} | Seller_VAT={vals['seller_direct_vat_liability']} | Net={vals['net_payout']}")
            if args.out:
                print(f"  Wrote UTF-8 BOM ledger -> {args.out}")
        return 0

    if args.command == "verify-webhook":
        body = Path(args.body_file).read_text(encoding="utf-8")
        ok = verify_standard_webhook(body, args.secret, args.id, args.timestamp, args.signature)
        print(json.dumps({"valid": ok, "webhook_id": args.id}, indent=2))
        return 0 if ok else 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
