# Multi-MoR & Stripe Payout CSV Reconciliation Troubleshooting Guide (2026–2027)

Practical accounting & engineering fixes for the 7 hidden CSV traps that break month-end SaaS bookkeeping across **Polar.sh**, **Paddle**, **Lemon Squeezy**, **Gumroad**, and **Stripe Direct**.

- **1-Click Local Multi-CSV Reconciler & Fee Simulator (Zero Upload)**: [https://mor-payout-pro.pages.dev](https://mor-payout-pro.pages.dev)
- **Unlock Unlimited Rows & Korean Zero-Rate VAT Ledger Export (`$15` Lifetime)**: [Buy on Polar.sh (`$15` One-Time)](https://buy.polar.sh/polar_cl_EAOb2lVraLTWw70NvVXmFiiQd2IaBOtQo82jg26ioVd)

## 7 Production Payout Traps & How to Fix Them

1. **Zero-Decimal Currency (`KRW` / `JPY`) 100x Trap in `_cents` Exports**:
   - Stripe and Polar APIs represent `$49.00 USD` as `4900` (minor units), **but** zero-decimal currencies (`KRW`, `JPY`, `VND`, `CLP`) are NOT multiplied by 100 (`₩49,000` is `49000`, NOT `4900000`). Blindly dividing by `100` understates KRW/JPY revenue by 100x; ignoring the `currency` column overstates KRW as `$49,000 USD` (1,435x error!).
2. **Standalone Negative Refund Rows (`-$49.00`) Inflating Gross Sales**:
   - Gumroad and Stripe balance CSVs emit refunds as a second row with negative gross (`-49.00`). Using `Math.abs()` naively turns a `-$49` refund into `+$49` Gross Revenue (`$98` total instead of `$49`!). Always route `rawGross < 0` or `status == "refund"` to `gross = 0, refund = abs(rawGross)`.
3. **Unrefunded Processing Fees & `$15–$20` Chargeback Dispute Penalties**:
   - Payment processors retain the original `2.9%–5% + $0.30–$0.50` fee on refunds and deduct an extra `$15` (Polar/Stripe/Lemon Squeezy) or `$20` (Paddle) dispute fee on chargebacks (`net = -$17.95` on a `$49` order). Always reconcile `impliedFee = Gross - Tax - Refund - Net` so your bank deposit matches to the exact cent.
4. **MoR Platform-Remitted VAT vs. Direct Stripe Seller VAT Liability (Korean Zero-Rate Export `영세율`)**:
   - **Merchant of Record (Polar, Paddle, Lemon Squeezy)**: The platform is the legal seller to end buyers and remits EU/UK/US VAT/Sales Tax directly. For Korean/non-US founders, your counterparty is the foreign MoR entity (eligible for **0% Zero-Rate Export VAT** documentation).
   - **Stripe Direct (Non-MoR)**: YOU are the legal seller of record; any `tax_amount` collected via Stripe Tax remains a seller-direct tax liability that must NEVER be netted into MoR-remitted VAT.
5. **European Semicolon `;` & Comma-Decimal (`1.200,50`) CSV Exports**:
   - European locale spreadsheets export `;`-delimited CSVs with `,` decimals (`"1.200,50"`). Standard `,`-only parsers collapse the entire row into Column A.
6. **Korean/CJK Mojibake in Microsoft Excel (`0xEF 0xBB 0xBF` UTF-8 BOM)**:
   - Windows Excel opens BOM-less UTF-8 CSVs as legacy CP949/ANSI, corrupting Korean/Japanese product names and `₩` symbols. Prepend `\uFEFF` before exporting.
7. **CSV Formula Injection (`=CMD|...` / `  =HYPERLINK(...)`)**:
   - Customer names or metadata starting with `=`, `+`, `-`, `@` (even after leading spaces!) execute formulas in Excel/Sheets unless prefixed with `'`.

## Import the Ready-to-Run `n8n` Month-End Workflow
- **[`integrations/n8n-monthly-mor-payout-tax-reconciler.json`](../integrations/n8n-monthly-mor-payout-tax-reconciler.json)** (`Workflows -> Import from File` in n8n v1.x — includes pinned multi-currency + refund + chargeback test data!).
