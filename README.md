# 2026–2027 Merchant of Record (MoR) Payout, Fee & SaaS Tax Reconciliation Kit (`n8n` + CLI)

Exact net take-home CLI, **import-ready `n8n` month-end reconciliation workflow**, and accounting troubleshooting guide for SaaS founders comparing **Polar.sh**, **Paddle**, **Lemon Squeezy** (sunsetting Mar 31, 2027), **Gumroad**, and **Stripe Billing + Stripe Tax**.

- **Interactive Fee Simulator & Multi-CSV Tax Reconciler**: [https://mor-payout-pro.pages.dev](https://mor-payout-pro.pages.dev)
- **Unlock Unlimited Multi-CSV Reconciliation & Zero-VAT Export (`$15` Lifetime)**: [Buy via Polar.sh (`$15` One-Time)](https://buy.polar.sh/polar_cl_EAOb2lVraLTWw70NvVXmFiiQd2IaBOtQo82jg26ioVd)

## Ready-to-Import `n8n` Month-End Workflow & Tax Guide

1. **[`integrations/n8n-monthly-mor-payout-tax-reconciler.json`](integrations/n8n-monthly-mor-payout-tax-reconciler.json)** — Import directly into `n8n` (`Workflows -> Import from File`). Automates monthly Polar.sh + Stripe payout reconciliation with **KRW/JPY zero-decimal 100x protection**, **negative refund & `$15` chargeback fee accounting**, **MoR Zero-VAT vs. Seller-Direct VAT separation**, and UTF-8 BOM Excel CSV attachment generation (includes pinned test dataset!).
2. **[`docs/TROUBLESHOOTING-MOR-PAYOUT-CSV-TAX.md`](docs/TROUBLESHOOTING-MOR-PAYOUT-CSV-TAX.md)** — Fixes for the 7 production CSV traps (`KRW`/`JPY` `_cents` 100x errors, negative refund gross inflation, dispute fee drift, Korean Export Zero-Rate VAT `영세율`, EU semicolon CSVs, and CSV Formula Injection).

## Run the Net Payout Benchmark Locally

```bash
git clone https://github.com/ballostark-wq/saas-mor-payout-tax-kit.git
cd saas-mor-payout-tax-kit
node bin/mor-calc.mjs 29 50
```

## Full Local-First B2B & Indie Founder Utility Suite
1. **[MoR Payout & Migration CFO Studio](https://mor-payout-pro.pages.dev)** — Merge Polar, Lemon Squeezy, Paddle, Gumroad, and Stripe payout CSVs 100% in your browser into an accountant-ready ledger (`$15` Lifetime).
2. **[InvoiceSpec Edge API](https://invoicespec-edge.pages.dev)** — Stateless EU EN 16931, Peppol v3.1.0 & German XRechnung 3.0.2 JSON-to-UBL 2.1 Edge API (`$9/mo`).
3. **[CleanTable Pro](https://cleantable-pro.pages.dev)** — Export complex `rowspan`/`colspan` merged HTML financial tables into clean UTF-8 BOM Excel CSV & Notion Markdown ([Chrome Web Store](https://chromewebstore.google.com/detail/cleantable-pro-table-to-c/pnlnbomogjpbdnmbejikleglnnciijjo)).
4. **[SafeShare Mask Pro](https://safeshare-mask-pro.pages.dev)** — Local screen-share PII redactor, irreversible blackbox & realistic demo dummy value replacer ([Chrome Web Store](https://chromewebstore.google.com/detail/safeshare-mask-pro-screen/lmkcnabfnndliggmndhlfkhfainokada)).

## Interactive Reverse-Price Calculator & Multi-CSV Reconciler

- Live Web Studio (100% Client-Side): https://mor-payout-pro.pages.dev
- Polar vs Lemon Squeezy (Mar 2027 Sunset) vs Paddle Benchmark: https://mor-payout-pro.pages.dev/polar-vs-lemonsqueezy-vs-paddle.html
- Gumroad Effective Fee Calculator (10%+$0.50 + Processing): https://mor-payout-pro.pages.dev/gumroad-fee-calculator.html
