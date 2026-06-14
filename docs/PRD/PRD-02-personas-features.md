# ZHENLI PRD — Section 4 & 5: User Personas & Core Features

---

## 4. User Personas

### Persona 1 — Startup Founder (Primary User)

| Attribute | Detail |
|-----------|--------|
| **Name** | Ahmed Raza |
| **Age** | 28 |
| **Role** | Co-founder & CEO, ByteFlow Technologies (Lahore) |
| **Company** | B2B SaaS startup, 18 employees, Series A (PKR 50M raised) |
| **Financial literacy** | Low — understands revenue and expenses, but not ratios, margins, or runway calculations |
| **Current tools** | QuickBooks for bookkeeping, Excel for ad-hoc analysis, WhatsApp for everything else |
| **Pain points** | (1) Doesn't know his runway until accountant tells him monthly. (2) Can't afford a CFO at PKR 200K/month. (3) Discovered a cash crisis 3 weeks late last quarter. (4) FBR deadline surprised him — paid PKR 45K penalty. |
| **Goals** | Know instantly if his company is in financial danger. Get told exactly what to do. |
| **Trigger** | Exports monthly P&L from QuickBooks as PDF, uploads to Zhenli |
| **Success metric** | Understands financial health in < 2 minutes, gets actionable PKR-denominated recommendations |

**Key quote:** *"I'm a developer, not a finance person. Just tell me if we're going to run out of money and what to do about it."*

### Persona 2 — SME Owner (Secondary User)

| Attribute | Detail |
|-----------|--------|
| **Name** | Fatima Zahra |
| **Age** | 45 |
| **Role** | Owner & Managing Director, Zara Home Textiles (Karachi) |
| **Company** | Retail/wholesale textiles, 8 employees, 12 years in business, PKR 13M annual revenue |
| **Financial literacy** | Medium — understands cash flow intuitively but doesn't use formal financial metrics |
| **Current tools** | Excel spreadsheet maintained by part-time bookkeeper, JazzCash for payments, paper invoices |
| **Pain points** | (1) Seasonal revenue dips catch her off guard every year. (2) Loan repayments clash with slow sales months. (3) FBR quarterly returns are stressful — always scrambling for cash. (4) Doesn't trust technology — needs simple, clear outputs. |
| **Goals** | See cash flow problems before they happen. Plan around seasonal dips. |
| **Trigger** | Downloads 3-month bank statement CSV from Meezan Bank, uploads to Zhenli |
| **Success metric** | Gets a plain-language warning about upcoming cash collision with specific PKR amounts and dates |

**Key quote:** *"I've been running this business for 12 years. I know something feels wrong, but I can't put numbers to it."*

### Persona 3 — Accountant (Power User)

| Attribute | Detail |
|-----------|--------|
| **Name** | Hassan Mirza, ACCA |
| **Age** | 35 |
| **Role** | Senior Partner, Mirza & Associates Chartered Accountants (Islamabad) |
| **Company** | Accounting firm serving 60+ SME clients |
| **Financial literacy** | Expert — ACCA qualified, 10 years experience |
| **Current tools** | Xero for clients, Excel for analysis, manual report writing in Word |
| **Pain points** | (1) Spends 4–6 hours per client on financial analysis and report writing. (2) Can only review each client quarterly. (3) Clients don't read his detailed reports — too much jargon. (4) Wants to offer "CFO advisory" service but can't scale beyond 15 clients. |
| **Goals** | Automate the grunt work of financial analysis. Scale advisory services to all 60 clients. Generate board-ready reports in minutes instead of hours. |
| **Trigger** | Exports Xero data as CSV, uploads to Zhenli for each client |
| **Success metric** | Gets a complete CFO-level analysis with board PDF in < 2 minutes instead of 4 hours |

**Key quote:** *"If Zhenli can do in 60 seconds what takes me 4 hours, I can finally serve all 60 clients properly."*

---

## 5. Core Features & Requirements

### 5.1 Functional Requirements

#### FR-1: Document Ingestion Engine

| ID | Requirement | Priority | Testable Criteria |
|----|------------|----------|-------------------|
| FR-1.1 | Accept PDF uploads up to 10MB | CRITICAL | Upload a 10MB PDF → system accepts and processes without error |
| FR-1.2 | Accept Excel (.xlsx, .xls) uploads up to 10MB | CRITICAL | Upload QuickBooks export .xlsx → system parses all sheets |
| FR-1.3 | Accept CSV uploads up to 5MB | CRITICAL | Upload bank statement CSV → system identifies columns correctly |
| FR-1.4 | Accept image uploads (PNG, JPG, JPEG) up to 5MB | CRITICAL | Upload mobile banking screenshot → OCR extracts text → financial data parsed |
| FR-1.5 | Accept pasted text via textarea | CRITICAL | Paste raw P&L text → system parses into structured data |
| FR-1.6 | Auto-detect document type (P&L, bank statement, balance sheet) | HIGH | Upload P&L → system correctly identifies it as P&L without user telling it |
| FR-1.7 | Accept company name and currency (PKR default) as metadata | CRITICAL | Company name appears in all generated outputs |
| FR-1.8 | Show upload progress with file type icon | HIGH | User sees progress bar and file type indicator during upload |
| FR-1.9 | Validate file type and size before processing | CRITICAL | Upload a .mp4 file → system rejects with clear error message |
| FR-1.10 | Support drag-and-drop upload interaction | HIGH | Drag PDF onto upload zone → file is accepted |

#### FR-2: Financial Signal Detection (7 Signals)

| ID | Signal | Detection Logic | Severity Thresholds | Priority |
|----|--------|----------------|---------------------|----------|
| FR-2.1 | Burn rate acceleration | MoM OPEX increase calculation | > 20% = CRITICAL, 10–20% = HIGH, 5–10% = MEDIUM | CRITICAL |
| FR-2.2 | Gross margin compression | Current margin vs prior period margin | Drop > 10pp = CRITICAL, 5–10pp = HIGH, 2–5pp = MEDIUM | CRITICAL |
| FR-2.3 | Revenue concentration risk | Single client % of total revenue | > 60% = CRITICAL, 40–60% = HIGH, 25–40% = MEDIUM | CRITICAL |
| FR-2.4 | Expense spike detection | Line-item MoM change analysis | > 50% = CRITICAL, 30–50% = HIGH, 15–30% = MEDIUM | CRITICAL |
| FR-2.5 | Runway shortfall alert | Cash ÷ monthly burn rate | < 3mo = CRITICAL, 3–6mo = HIGH, 6–9mo = MEDIUM | CRITICAL |
| FR-2.6 | Accounts receivable aging | % of receivables overdue 60+ days | > 70% = CRITICAL, 50–70% = HIGH, 30–50% = MEDIUM | HIGH |
| FR-2.7 | FBR tax liability risk | Upcoming quarterly tax ÷ cash reserve | > 80% = CRITICAL, 60–80% = HIGH, 40–60% = MEDIUM | HIGH |

**Testable criteria for each signal:** Given Demo Scenario 1 input data, signal FR-2.1 returns severity CRITICAL with burn rate 28% (> 20% threshold). All 7 signals must produce correct severity for both demo datasets.

#### FR-3: Risk Narrative Generation

| ID | Requirement | Priority | Testable Criteria |
|----|------------|----------|-------------------|
| FR-3.1 | Generate plain-language risk explanation for each detected signal | CRITICAL | Narrative contains zero accounting jargon — validated by non-finance reader |
| FR-3.2 | Include root cause identification for each signal | CRITICAL | Narrative identifies "payroll increased 28% while revenue remained flat" |
| FR-3.3 | Quantify financial impact in PKR | CRITICAL | Narrative includes specific PKR amounts (e.g., "PKR 600K monthly cash deficit") |
| FR-3.4 | Classify urgency as CRITICAL / HIGH / MEDIUM / LOW | CRITICAL | Each signal has exactly one urgency badge |
| FR-3.5 | Project consequence of inaction | HIGH | Narrative includes "if no action taken, cash flow turns negative in 3 months" |
| FR-3.6 | Generate overall financial health score (0–100) | HIGH | Score calculated as weighted average of all 7 signal severities |
| FR-3.7 | Compose board-level summary (3 sentences max) | HIGH | Summary suitable for sharing with investors/board |

#### FR-4: Action Plan Generation

| ID | Requirement | Priority | Testable Criteria |
|----|------------|----------|-------------------|
| FR-4.1 | Generate exactly 3 ranked corrective actions | CRITICAL | Output contains exactly 3 actions, ranked by impact |
| FR-4.2 | Each action includes specific PKR amount | CRITICAL | Action 1 shows "Defer vendor payments PKR 180K" |
| FR-4.3 | Each action includes timeline (immediate / this week / this month) | CRITICAL | Each action has exactly one timeline classification |
| FR-4.4 | Each action includes projected runway/cash impact | CRITICAL | Action 1 shows "+6 weeks runway" |
| FR-4.5 | Each action includes reasoning explanation | HIGH | Reasoning explains why this action was ranked #1 |
| FR-4.6 | Actions are contextually appropriate for Pakistani SMEs | HIGH | Actions reference PKR, Pakistani vendors, FBR deadlines — not USD or US context |
| FR-4.7 | Actions are realistic for resource-constrained SMEs | HIGH | No action suggests "hire a CFO" or "raise a bridge round" — these are impractical |

#### FR-5: Action Simulation Engine (4 Simulations)

| ID | Simulation | Implementation | Artifact Produced | Priority |
|----|-----------|---------------|-------------------|----------|
| FR-5.1 | WhatsApp alert to founder | Mock Twilio WhatsApp API call | WhatsApp message preview (green bubble UI) showing risk summary + top action | CRITICAL |
| FR-5.2 | ERP journal entry | Mock POST to ERP API endpoint | Journal entry card showing date, account, debit/credit amounts in PKR | CRITICAL |
| FR-5.3 | Board-ready PDF brief | WeasyPrint PDF generation | Downloadable 1-page PDF with company name, risk summary, action plan, runway chart | CRITICAL |
| FR-5.4 | Vendor payment extension email | Email template rendering | Email preview showing To, Subject, Body with specific vendor name and PKR amounts | CRITICAL |

**Testable criteria:** Each simulation must produce a visible artifact in the UI within 10 seconds of triggering. The board PDF must be downloadable as a real .pdf file.

#### FR-6: Outcome Visualisation

| ID | Requirement | Priority | Testable Criteria |
|----|------------|----------|-------------------|
| FR-6.1 | Before vs after runway chart | CRITICAL | Area chart shows two lines: current trajectory (3.2mo) vs post-action (4.8mo) |
| FR-6.2 | 3-scenario waterfall chart | CRITICAL | Chart shows base, optimistic, conservative cash projections |
| FR-6.3 | Monthly cash position waterfall | HIGH | Bar chart showing month-by-month cash inflow/outflow |
| FR-6.4 | Action execution log with timestamps | CRITICAL | Table showing each simulation with timestamp, status, and result |
| FR-6.5 | Agent reasoning trace panel | CRITICAL | Expandable panel showing each agent's reasoning steps, decisions, and handoffs |
| FR-6.6 | Next review date recommendation | HIGH | System suggests "Next financial review: 15 June 2026" |
| FR-6.7 | Export full report as PDF | HIGH | Download button generates complete analysis report as PDF |

#### FR-7: Agent Trace & Reasoning Display

| ID | Requirement | Priority | Testable Criteria |
|----|------------|----------|-------------------|
| FR-7.1 | Show which agent is currently active | CRITICAL | UI highlights "Risk Narrator Agent" while it's running |
| FR-7.2 | Display each agent's reasoning steps in real-time | CRITICAL | As agent processes, reasoning text streams to the UI |
| FR-7.3 | Show agent handoff transitions | CRITICAL | UI animates transition from Scanner → Narrator → Planner → Executor |
| FR-7.4 | Show decision points and choices made | HIGH | "Classified burn rate as CRITICAL because 28% > 20% threshold" |
| FR-7.5 | Expandable/collapsible reasoning log per agent | HIGH | Click agent name → full reasoning log expands |
| FR-7.6 | Export agent trace as JSON for hackathon submission | CRITICAL | Download button produces valid JSON trace file |

### 5.2 Non-Functional Requirements

| ID | Category | Requirement | Target | Priority |
|----|----------|------------|--------|----------|
| NFR-1 | Performance | End-to-end pipeline completion time | < 60 seconds for standard P&L PDF | CRITICAL |
| NFR-2 | Performance | File upload and parsing | < 10 seconds for 5MB file | HIGH |
| NFR-3 | Performance | UI rendering after data received | < 2 seconds for dashboard | HIGH |
| NFR-4 | Reliability | Pipeline success rate on demo data | 100% (demo data must always work) | CRITICAL |
| NFR-5 | Reliability | Graceful error handling | System shows user-friendly error if parsing fails | HIGH |
| NFR-6 | Responsiveness | Mobile viewport support | Fully functional at 375px width | CRITICAL |
| NFR-7 | PWA | Installable on Android Chrome | Passes Chrome PWA install criteria | CRITICAL |
| NFR-8 | PWA | Installable on iOS Safari | Add to Home Screen works on iOS 16+ | CRITICAL |
| NFR-9 | PWA | Offline indication | Shows "offline" banner when no network | HIGH |
| NFR-10 | PWA | Service worker caching | Static assets cached for offline access | HIGH |
| NFR-11 | Accessibility | Touch targets | Minimum 44px tap targets on mobile | HIGH |
| NFR-12 | Accessibility | Colour contrast | WCAG AA compliance for all text | MEDIUM |
| NFR-13 | Security | File upload validation | Reject non-allowed file types server-side | HIGH |
| NFR-14 | Security | No PII storage | Financial data not persisted after session | HIGH |
| NFR-15 | Deployment | Frontend uptime | Vercel — 99.9% availability | HIGH |
| NFR-16 | Deployment | Backend uptime | Railway/Render — 99% availability | HIGH |
