# SaaS Merchant of Record (MoR) Payout, Reverse-Pricing & Offline Tax CSV Toolkit

**100% Free & Offline Open-Source CLI + Library (`MIT License` · `No API Key Required` · `Zero Telemetry` · `Zero External Dependencies`)**

Local standard-library CLI and accounting reconciliation toolkit for SaaS founders comparing **Polar.sh**, **Paddle**, **Lemon Squeezy**, **Gumroad**, and **Stripe Billing + Stripe Tax** — implemented in **both Python 3 (`mor_toolkit.py`) and Node.js (`bin/mor-calc.mjs`)**.

Runs **100% locally offline** with zero API keys, zero npm/pip dependencies, and zero server uploads.


## Instant Zero-Install Execution (`npx` · `uvx` · `pip` — Zero Dependencies)

Run directly from GitHub without cloning or installing any third-party packages:

```bash
# Node.js 18+ (Zero-install one-liner via npx)
npx --yes github:ballostark-wq/saas-mor-payout-tax-kit --selftest

# Python 3.9+ (Install CLI globally via pipx / uv / pip directly from Git)
pip install git+https://github.com/ballostark-wq/saas-mor-payout-tax-kit.git
mor-calc --selftest
```

> **Need a Zero-Install Browser GUI, Chrome Extension, or Hosted REST API for Non-CLI Teammates?**
> Companion Pro Edition: **[https://mor-payout-pro.pages.dev](https://mor-payout-pro.pages.dev)** — *100% Browser GUI Multi-Platform CSV Merger (50,000+ rows) & Printable CPA / Zero-Rated VAT Tax Reconciliation Certificates ($15 Lifetime)*. (This CLI repository itself remains 100% free, offline, and MIT-licensed forever.)

## 3-Second Offline Quickstart

```bash
git clone https://github.com/ballostark-wq/saas-mor-payout-tax-kit.git
cd saas-mor-payout-tax-kit

# 1) Run built-in offline unit tests (Python 3 & Node.js)
python3 mor_toolkit.py --selftest
node bin/mor-calc.mjs --selftest

# 2) Compare net take-home & effective fee drag across all 5 billing stacks
python3 mor_toolkit.py compare --price 29 --sales 50 --vat 19
node bin/mor-calc.mjs 29 50

# 3) Reverse-solve exact list price needed to net $25.00/order after platform + FX fees
python3 mor_toolkit.py reverse --target-net 25.00 --sales 50

# 4) Reconcile local multi-provider payout CSVs offline (KRW/JPY 100x guard + MoR vs Seller VAT split)
python3 mor_toolkit.py reconcile fixtures/sample-payout-orders.csv -o /tmp/reconciled-utf8bom.csv
```

## What Runs 100% Locally Offline (MIT Open-Source Core)

1. **5-Provider Net Payout & Fee Drag Calculator (`compare`)**:
   - Models base platform fee, international card surcharge, cross-border payout FX spread, fixed wire/payout drag, and fee-on-VAT sensitivity across **Polar.sh**, **Paddle**, **Lemon Squeezy**, **Stripe + Stripe Tax**, and **Gumroad**.
2. **Target Take-Home Reverse Price Solver (`reverse`)**:
   - Solves the exact list price required per provider to hit a target net payout per order.
3. **Offline Payout CSV Normalizer & Tax Reconciler (`reconcile`)**:
   - Auto-detects standard `,` vs. European `;` CSV delimiters.
   - Protects zero-decimal currencies (`KRW`, `JPY`, `VND`, `CLP`) against `100x` `_cents` scaling bugs.
   - Separates **MoR platform-remitted VAT** (0% export documentation for non-US/EU founders) from **Stripe seller-direct VAT liabilities**.
   - Prevents negative refund rows from inflating gross sales, accounts for unrefunded processor/chargeback fees, neutralizes `=CMD` CSV formula injection, and exports Excel-ready UTF-8 BOM ledgers.
4. **Offline Standard Webhooks Verifier (`verify-webhook` & [`snippets/stateless_webhook_and_license.md`](snippets/stateless_webhook_and_license.md))**:
   - Verifies `Polar.sh` / Standard Webhooks (`HMAC-SHA256` `webhook-id.webhook-timestamp.body`) signatures locally without network calls.

## Repository Structure

- `mor_toolkit.py` — Standalone Python 3 stdlib CLI & library (`--selftest`, `compare`, `reverse`, `reconcile`, `verify-webhook`).
- `bin/mor-calc.mjs` — Standalone Node.js ESM stdlib CLI (`--selftest`, benchmark, `reverse`, `reconcile`).
- `fixtures/sample-payout-orders.csv` — Multi-currency (`USD` + `KRW`) + refund test dataset.
- `snippets/stateless_webhook_and_license.md` — Zero-dependency Cloudflare Workers & Python Standard Webhooks verification snippets.
- `docs/TROUBLESHOOTING-MOR-PAYOUT-CSV-TAX.md` — Accounting & engineering guide for the 7 production CSV payout traps.
- `integrations/n8n-monthly-mor-payout-tax-reconciler.json` — Import-ready `n8n` monthly workflow template.

## Open-Core Scope & Optional Browser CFO Visual Studio

- **Always Free & Local (`MIT` Open-Source)**: All CLI calculators, reverse-pricing solvers, single/scripted local CSV reconciliation, webhook verification, and `n8n` templates run offline for free with no API key.
- **Optional Browser Visual Simulator & Multi-File CFO Ledger ([MoR Payout & CFO Studio](https://mor-payout-pro.pages.dev))**: Interactive client-side visual cohort charts, Lemon Squeezy migration margin simulator, and multi-file drag-and-drop accountant journal export in the browser (`$15` one-time license for unlimited multi-file batches).

## Remote MCP Server (Streamable HTTP · Claude Code / Cursor / Official MCP Registry)

Registry ID: **`io.github.ballostark-wq/mor-payout-tax-mcp`** (`https://mor-payout-pro.pages.dev/mcp`)

Connect any MCP client directly over stateless Streamable HTTP (`compare_mor_net_payout` + `reconcile_payout_csv_batch`, `0` bytes retained):

```bash
# Claude Code 1-line remote MCP setup
claude mcp add --transport http mor-payout-tax-mcp https://mor-payout-pro.pages.dev/mcp
```

## License

Released under the [MIT License](LICENSE).
