# ZHENLI PRD — Section 9: Demo Scenarios

---

## 9. Demo Scenarios

### 9.1 Demo Scenario 1 — Startup P&L Crisis (PRIMARY DEMO)

#### Company Profile

| Attribute | Detail |
|-----------|--------|
| Company | ByteFlow Technologies (Pvt.) Ltd. |
| Location | Lahore, Punjab, Pakistan |
| Industry | B2B SaaS — developer tools |
| Employees | 18 (12 engineers, 3 sales, 2 ops, 1 founder/CEO) |
| Stage | Series A (PKR 50M raised, 8 months ago) |
| Fiscal year | July–June |
| Accounting tool | QuickBooks Online |

#### Input Document — October 2026 P&L Statement (PDF from QuickBooks)

```
BYTEFLOW TECHNOLOGIES (PVT.) LTD.
PROFIT & LOSS STATEMENT
Period: October 2026

REVENUE
  SaaS Subscriptions          PKR 2,100,000
  Professional Services       PKR   500,000
  One-time Setup Fees         PKR   200,000
  ─────────────────────────────────────────
  TOTAL REVENUE               PKR 2,800,000

COST OF GOODS SOLD
  Cloud Infrastructure (AWS)  PKR   840,000
  Third-party APIs            PKR   392,000
  Customer Support Staff      PKR   700,000
  ─────────────────────────────────────────
  TOTAL COGS                  PKR 1,932,000

GROSS PROFIT                  PKR   868,000
GROSS MARGIN                  31.0%

OPERATING EXPENSES
  Payroll & Benefits          PKR 1,800,000
  Office Rent (Arfa Tower)    PKR   280,000
  SaaS Subscriptions          PKR   120,000
  Marketing & Events          PKR   180,000
  Travel & Entertainment      PKR    85,000
  Professional Services       PKR    60,000
  Utilities & Internet        PKR    45,000
  Miscellaneous               PKR    30,000
  ─────────────────────────────────────────
  TOTAL OPEX                  PKR 2,600,000

TOTAL EXPENSES                PKR 4,532,000

NET INCOME (LOSS)             PKR (600,000)    ← Monthly loss

BALANCE SHEET SNAPSHOT
  Cash & Bank                 PKR 1,920,000
  Accounts Receivable         PKR   450,000
  Total Current Liabilities   PKR   680,000

PRIOR PERIOD COMPARISON (September 2026)
  Revenue                     PKR 2,750,000
  COGS                        PKR 1,595,000
  Gross Margin                42.0%
  Payroll                     PKR 1,406,000
  Total OPEX                  PKR 2,030,000
  Net Income                  PKR (125,000)
```

#### Expected Agent Outputs

**Agent 1 — Financial Scanner Output:**

Detected Signals (3 of 7):
1. **Burn Rate Acceleration — CRITICAL** | OPEX increased from PKR 2,030K → PKR 2,600K = 28% MoM increase (threshold: 20%)
2. **Gross Margin Compression — CRITICAL** | Margin dropped from 42% → 31% = 11 percentage point decline (threshold: 5pp)
3. **Runway Shortfall — CRITICAL** | Cash PKR 1,920K ÷ Monthly burn PKR 600K = 3.2 months runway (threshold: 6 months)

Not Detected (4 of 7):
- Revenue Concentration: Top client 28% (threshold 40%) ✅
- Expense Spike: Payroll 28% — just below 30% threshold. Flagged as near-miss. ⚠️
- AR Aging: 35% overdue 60+ days (threshold 50%) ✅
- FBR Tax Risk: Q2 tax PKR 220K vs cash PKR 1,920K = 11.5% (threshold 60%) ✅

Health Score: **28/100** (CRITICAL)

**Agent 2 — Risk Narrator Output:**

> **Board Summary:**
> ByteFlow is losing PKR 600,000 every month. Your team costs went up 28% last month (PKR 1.4M → PKR 1.8M) but revenue barely moved. Your profit margin crashed from 42% to 31%. At this rate, you have 3.2 months of cash left — that's late January 2027. You need to act this week.
>
> **Signal 1 — Runway Shortfall (CRITICAL):**
> You have PKR 1.92 million in the bank and you're losing PKR 600,000 per month. That gives you exactly 3.2 months before the money runs out. In practical terms: you can make payroll in November, December, and most of January. After that, you cannot pay your team.
>
> **Signal 2 — Burn Rate Acceleration (CRITICAL):**
> Your monthly expenses jumped 28% in one month — from PKR 2.03 million to PKR 2.6 million. The main driver is payroll: you added headcount (or gave raises) that increased payroll from PKR 1.4M to PKR 1.8M. This happened while revenue only grew 1.8%. You're spending faster than you're earning.
>
> **Signal 3 — Gross Margin Compression (CRITICAL):**
> For every PKR 100 you earn, you used to keep PKR 42 after direct costs. Now you only keep PKR 31. Your cloud costs (AWS) and third-party API costs grew faster than revenue. This means even if you cut all operating expenses to zero, you'd barely break even.

**Agent 3 — Action Planner Output:**

| Rank | Action | PKR Saved | Timeline | Runway Impact |
|------|--------|-----------|----------|---------------|
| #1 | Defer vendor payments (AWS, APIs) by 30 days | PKR 180,000 | Immediate | +6 weeks |
| #2 | Cancel unused SaaS subscriptions (audit all 12 tools) | PKR 45,000/mo | This week | +3 weeks (cumulative) |
| #3 | Freeze all discretionary spending (travel, events, misc) | PKR 75,000 | Immediate | +2.5 weeks |

Combined impact: Runway extends from **3.2 months → 4.8 months** (+50%)

**Agent 4 — Execution Agent Output:**

Simulation 1 — WhatsApp Alert:
```
🚨 CRITICAL FINANCIAL ALERT — ByteFlow Technologies

Your runway is at 3.2 months (PKR 1.92M cash, PKR 600K monthly burn).

⚡ Top action: Defer vendor payments (PKR 180K) — adds 6 weeks of runway.

📊 Full analysis: https://zhenli.app/analysis/bf-oct-2026

— Zhenli AI CFO
```

Simulation 2 — ERP Journal Entry:
| Date | Description | Account | Debit (PKR) | Credit (PKR) |
|------|-------------|---------|-------------|--------------|
| 16-May-2026 | Vendor payment deferral — 30 day extension | 2100 Accounts Payable | 180,000 | — |
| 16-May-2026 | Vendor payment deferral — 30 day extension | 1000 Cash & Bank | — | 180,000 |

Simulation 3 — Board PDF Brief:
- 1-page PDF titled "ByteFlow Technologies — Financial Risk Brief — October 2026"
- Sections: Executive Summary, Risk Signals (3 detected), Action Plan (3 ranked), Runway Projection Chart
- Downloadable via `/api/v1/analyze/{id}/artifacts/board-brief.pdf`

Simulation 4 — Vendor Email:
```
To: accounts@cloudservices.pk
Subject: Request: 30-Day Payment Extension — ByteFlow Technologies

Dear Accounts Team,

I hope this message finds you well. I'm writing regarding our outstanding
invoice #INV-2026-089 for PKR 180,000, currently due on 25 May 2026.

We would like to request a 30-day extension, moving the payment date
to 24 June 2026. ByteFlow Technologies values our partnership and we
want to assure you that this is a temporary cash flow management measure.

We are committed to maintaining our business relationship and will ensure
full payment by the extended date.

Please let me know if this arrangement works for your team. I'm happy
to discuss over a call if preferred.

Best regards,
Ahmed Raza
CEO, ByteFlow Technologies (Pvt.) Ltd.
+92-300-1234567
```

#### Before/After Metrics for Demo

| Metric | Before | After | Change |
|--------|--------|-------|--------|
| Monthly burn | PKR 600,000 | PKR 300,000 | -50% |
| Cash runway | 3.2 months | 4.8 months | +50% |
| Actions simulated | 0 | 4 | — |
| Time to insight | 2–4 weeks | 60 seconds | -99.9% |

#### Demo Timing Script

| Time | Screen | Action | Narration |
|------|--------|--------|-----------|
| 0:00 | Upload | Drag PDF onto upload zone | "Here's a real P&L statement from a Lahore-based SaaS startup" |
| 0:05 | Upload | Enter "ByteFlow Technologies", click Analyse | "One click and Zhenli takes over" |
| 0:08 | Trace | Watch Scanner agent process | "The Financial Scanner is reading every line item..." |
| 0:15 | Trace | Watch Narrator agent process | "Now the Risk Narrator is writing a plain-language briefing..." |
| 0:25 | Trace | Watch Planner agent process | "The Action Planner is generating corrective actions in PKR..." |
| 0:35 | Trace | Watch Executor agent process | "And now it's simulating real actions — WhatsApp, ERP, email..." |
| 0:45 | Dashboard | Review health score (28/100) | "Health score: 28 out of 100. Three critical signals detected." |
| 0:50 | Dashboard | Expand burn rate signal | "Burn rate up 28% — payroll grew but revenue didn't" |
| 0:55 | Actions | View 3 ranked actions | "Three actions, ranked by runway impact, all in PKR" |
| 1:00 | Actions | Show WhatsApp preview | "The founder already got a WhatsApp alert with the top action" |
| 1:05 | Actions | Show vendor email | "And this email to the vendor was auto-drafted, ready to send" |
| 1:10 | Actions | Download board PDF | "A board-ready one-pager, generated in seconds" |
| 1:15 | Outcome | Show before/after chart | "Runway extended from 3.2 to 4.8 months. Crisis averted." |
| 1:20 | Outcome | Show 3-scenario model | "Base, optimistic, and conservative projections" |

**Total demo duration: ~80 seconds** (budget 60 seconds for smooth demo)

---

### 9.2 Demo Scenario 2 — Bank Statement Analysis (SECONDARY DEMO)

#### Company Profile

| Attribute | Detail |
|-----------|--------|
| Company | Zara Home Textiles |
| Location | Karachi, Sindh, Pakistan |
| Industry | Retail/wholesale home textiles |
| Employees | 8 (3 sales, 2 warehouse, 1 bookkeeper, 1 driver, owner) |
| Stage | Established SME — 12 years in business |
| Annual revenue | PKR 13M |
| Banking | Meezan Bank (Islamic banking) |

#### Input Document — 3-Month Bank Statement (CSV from Meezan Bank)

```csv
Date,Description,Debit,Credit,Balance
2026-08-01,Opening Balance,,,1450000
2026-08-03,Customer Payment - Al-Noor Interiors,,380000,1830000
2026-08-05,Supplier - Faisalabad Fabrics,520000,,1310000
2026-08-10,Utility Bill - KE,35000,,1275000
2026-08-12,Customer Payment - Habib Furnishings,,290000,1565000
2026-08-15,Payroll - August,480000,,1085000
2026-08-18,Customer Payment - Defence Housing,,180000,1265000
2026-08-22,Rent - North Nazimabad Warehouse,120000,,1145000
2026-08-25,Supplier - Multan Textiles,340000,,805000
2026-08-28,Customer Payment - Misc Retail,,420000,1225000
2026-09-01,Opening Balance,,,1225000
2026-09-05,Customer Payment - Al-Noor Interiors,,350000,1575000
2026-09-08,Supplier - Faisalabad Fabrics,480000,,1095000
2026-09-10,FBR Q1 Tax Payment,180000,,915000
2026-09-12,Customer Payment - Habib Furnishings,,210000,1125000
2026-09-15,Payroll - September,480000,,645000
2026-09-18,Utility Bill - KE + SSGC,42000,,603000
2026-09-20,Customer Payment - Defence Housing,,150000,753000
2026-09-22,Rent - North Nazimabad Warehouse,120000,,633000
2026-09-25,Supplier - Multan Textiles,280000,,353000
2026-09-28,Customer Payment - Misc Retail,,310000,663000
2026-10-01,Opening Balance,,,663000
2026-10-05,Customer Payment - Al-Noor Interiors,,220000,883000
2026-10-08,Supplier - Faisalabad Fabrics,350000,,533000
2026-10-10,Utility Bill - KE,38000,,495000
2026-10-15,Payroll - October,480000,,15000
2026-10-18,Customer Payment - Habib Furnishings,,130000,145000
2026-10-20,Customer Payment - Misc Retail,,145000,290000
2026-10-25,Rent - North Nazimabad Warehouse,120000,,170000
```

Key derived metrics:
- Monthly revenue trend: Aug PKR 1,270K → Sep PKR 1,020K → Oct PKR 495K (seasonal dip)
- Current balance: PKR 170,000
- Loan repayment due: PKR 380,000 in 45 days (Dec 1)
- FBR Q2 tax estimated: PKR 195,000 due Jan 15
- Combined obligations next 75 days: PKR 575,000
- Projected cash available: ~PKR 290,000 (shortfall PKR 285,000)

#### Expected Agent Outputs Summary

**Detected Signals (2 of 7):**
1. **Runway Shortfall — CRITICAL** | Cash PKR 170K, monthly obligations PKR 600K+ = < 1 month runway
2. **FBR Tax Liability Risk — HIGH** | Q2 tax PKR 195K = 114% of current cash (PKR 170K)

**Risk Narrative Key Points:**
- Seasonal revenue dip (Oct = 39% of Aug revenue) colliding with fixed obligations
- PKR 380K loan repayment + PKR 195K FBR tax = PKR 575K due in 75 days
- Only PKR 290K projected available = PKR 285K shortfall
- If no action: missed loan payment (credit damage) + FBR penalty + potential warehouse eviction

**3 Actions:**
1. Apply for 60-day revolving credit facility (PKR 500K) from Meezan Bank — Immediate
2. Advance inventory purchases before cash dip to maintain stock — This week
3. Negotiate loan repayment deferral (30-day extension) — This week

**4 Simulations:**
1. Bank inquiry email drafted for revolving credit application
2. WhatsApp alert to Fatima (owner) with cash collision warning
3. Board brief PDF with seasonal cash flow chart
4. Loan deferral request letter to Meezan Bank

**Before/After:**
| Metric | Before | After |
|--------|--------|-------|
| Cash shortfall risk | PKR 285,000 | PKR 0 (covered) |
| Runway | < 1 month | 3+ months (with credit facility) |
| FBR penalty risk | HIGH | MITIGATED |

**Demo duration target: 45 seconds**
