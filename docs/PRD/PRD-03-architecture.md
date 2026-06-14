# ZHENLI PRD — Section 6 & 7: Antigravity Architecture & Technical Specs

---

## 6. Google Antigravity Agent Architecture

### 6.1 Pipeline Overview

```
Upload → [Agent 1: Scanner] → [Agent 2: Narrator] → [Agent 3: Planner] → [Agent 4: Executor] → Dashboard
```

Each agent runs as a discrete Antigravity task with its own workplan, reasoning trace, and handoff contract.

### 6.2 Agent 1 — Financial Scanner Agent

| Attribute | Detail |
|-----------|--------|
| **Name** | `financial_scanner` |
| **Role** | Document ingestion, parsing, structured data extraction, signal detection |
| **Inputs** | Raw file (PDF/Excel/CSV/Image/Text) + company metadata (name, currency) |
| **Tools** | PyMuPDF, pdfplumber (PDF), openpyxl + pandas (Excel/CSV), Pytesseract (OCR), Gemini API (structure extraction) |
| **Outputs** | `SignalReport` JSON — structured KPIs + 7 signal severity scores |

**Reasoning Steps:**
1. Detect file type → route to appropriate parser
2. Extract raw text/tabular data from document
3. Use Gemini to identify and normalise financial line items (revenue, COGS, OPEX, payroll, etc.)
4. Calculate financial ratios: gross margin, burn rate, runway, AR aging
5. Evaluate each of 7 signals against threshold logic
6. Assign severity score (CRITICAL/HIGH/MEDIUM/LOW) per signal
7. Package into `SignalReport` JSON

**Handoff Condition:** All 7 signals evaluated (even if "not detected") → pass `SignalReport` to Agent 2

**Output Schema:**
```json
{
  "company_name": "ByteFlow Technologies",
  "currency": "PKR",
  "period": "October 2026",
  "kpis": {
    "revenue": 2800000,
    "cogs": 1932000,
    "gross_profit": 868000,
    "gross_margin_pct": 31.0,
    "prior_gross_margin_pct": 42.0,
    "total_opex": 3400000,
    "payroll": 1800000,
    "prior_payroll": 1406000,
    "net_income": -600000,
    "cash_balance": 1920000,
    "monthly_burn": 600000,
    "runway_months": 3.2,
    "accounts_receivable": 450000,
    "ar_overdue_60_plus_pct": 35,
    "top_client_revenue_pct": 28,
    "fbr_quarterly_tax_due": 220000
  },
  "signals": [
    {"id": "burn_rate", "name": "Burn Rate Acceleration", "detected": true, "value": 28, "threshold": 20, "severity": "CRITICAL", "detail": "MoM OPEX increase 28%"},
    {"id": "margin_compression", "name": "Gross Margin Compression", "detected": true, "value": 11, "threshold": 5, "severity": "CRITICAL", "detail": "Margin dropped 11pp (42% → 31%)"},
    {"id": "revenue_concentration", "name": "Revenue Concentration Risk", "detected": false, "value": 28, "threshold": 40, "severity": "NONE"},
    {"id": "expense_spike", "name": "Expense Spike Detection", "detected": true, "value": 28, "threshold": 30, "severity": "HIGH", "detail": "Payroll up 28% MoM"},
    {"id": "runway_shortfall", "name": "Runway Shortfall Alert", "detected": true, "value": 3.2, "threshold": 6, "severity": "CRITICAL", "detail": "3.2 months runway remaining"},
    {"id": "ar_aging", "name": "Accounts Receivable Aging", "detected": false, "value": 35, "threshold": 50, "severity": "NONE"},
    {"id": "fbr_tax_risk", "name": "FBR Tax Liability Risk", "detected": false, "value": 11.5, "threshold": 60, "severity": "NONE"}
  ],
  "overall_health_score": 28,
  "timestamp": "2026-05-16T10:30:00Z"
}
```

### 6.3 Agent 2 — Risk Narrator Agent

| Attribute | Detail |
|-----------|--------|
| **Name** | `risk_narrator` |
| **Role** | Convert signals into plain-language CFO briefing |
| **Inputs** | `SignalReport` JSON from Agent 1 |
| **Tools** | Gemini API (narrative generation), PKR impact calculator, urgency classifier |
| **Outputs** | `RiskNarrative` JSON — plain-language briefing with urgency and PKR impact |

**Reasoning Steps:**
1. Receive `SignalReport` → sort signals by severity (CRITICAL first)
2. For each detected signal, compose plain-language explanation (no jargon)
3. Identify root cause by correlating multiple signals
4. Calculate total PKR impact of all detected risks
5. Project consequence of inaction (months until cash negative)
6. Generate 3-sentence board-level summary
7. Assign overall urgency classification

**Handoff Condition:** Narrative complete with all detected signals explained → pass to Agent 3

**Output Schema:**
```json
{
  "overall_urgency": "CRITICAL",
  "health_score": 28,
  "board_summary": "ByteFlow is burning PKR 600K more than it earns monthly. Payroll grew 28% while revenue stayed flat, compressing margins from 42% to 31%. At current burn, cash runs out in 3.2 months.",
  "signal_narratives": [
    {
      "signal_id": "runway_shortfall",
      "severity": "CRITICAL",
      "headline": "You have 3.2 months of cash left",
      "explanation": "Your company is spending PKR 3.4M per month but earning only PKR 2.8M. That's a PKR 600K monthly deficit. With PKR 1.92M in the bank, you'll run out of cash by late January 2027 unless you act now.",
      "root_cause": "Payroll increased 28% month-over-month (PKR 1.4M → PKR 1.8M) without corresponding revenue growth.",
      "pkr_impact": 600000,
      "inaction_consequence": "Cash flow turns negative. Unable to make payroll by February 2027. Forced layoffs or shutdown."
    }
  ],
  "total_monthly_pkr_at_risk": 600000,
  "projected_cash_negative_date": "2027-01-28"
}
```

### 6.4 Agent 3 — Action Planner Agent

| Attribute | Detail |
|-----------|--------|
| **Name** | `action_planner` |
| **Role** | Generate ranked corrective action plan |
| **Inputs** | `RiskNarrative` + `SignalReport` from Agents 1 & 2 + Company scan history context |
| **Tools** | Financial action library, PKR impact modeller, runway projector, Gemini API, `get_company_context()` |
| **Outputs** | `ActionPlan` JSON — 3 ranked actions with PKR amounts and impact projections |

**Reasoning Steps:**
1. Call `get_company_context()` to fetch company scan history.
2. Receive narrative + signals → identify actionable levers. If consecutive CRITICAL detected, trigger urgency escalation.
3. Query financial action library for applicable corrective actions
4. For each candidate action, calculate: PKR savings, runway extension, feasibility score
5. Rank by highest runway extension per PKR effort
6. Apply Pakistani context filters (FBR deadlines, vendor norms, SME constraints)
7. Validate actions are realistic for resource-constrained SME
8. Generate 3 final ranked actions with full detail

**Handoff Condition:** 3 actions ranked and validated → pass to Agent 4

**Output Schema:**
```json
{
  "actions": [
    {
      "rank": 1,
      "title": "Defer vendor payments by 30 days",
      "description": "Negotiate 30-day payment extensions with your top 3 non-critical vendors. This is standard practice in Pakistani business and most vendors will agree if asked professionally.",
      "pkr_amount": 180000,
      "timeline": "immediate",
      "projected_runway_impact_weeks": 6,
      "projected_new_runway_months": 4.2,
      "reasoning": "Ranked #1 because it provides the largest runway extension (6 weeks) with zero cost — only requires a conversation with vendors. Pakistani vendor relationships typically accommodate 30-day deferrals.",
      "risk": "Minor vendor relationship strain. Mitigated by professional communication."
    },
    {
      "rank": 2,
      "title": "Cancel unused SaaS subscriptions",
      "description": "Audit all software subscriptions. Cancel tools with < 3 active users. Typical SME waste: 15-25% of SaaS spend on unused tools.",
      "pkr_amount": 45000,
      "timeline": "this_week",
      "projected_runway_impact_weeks": 3,
      "projected_new_runway_months": 4.5,
      "reasoning": "Ranked #2 because it's a permanent monthly saving with no operational impact. PKR 45K/month compounds to PKR 540K annual savings.",
      "risk": "Minimal. May need to find alternatives for 1-2 tools."
    },
    {
      "rank": 3,
      "title": "Freeze discretionary spending this month",
      "description": "Implement immediate freeze on: team dinners, conference travel, office supplies above PKR 5K, and any non-essential purchases. Review and lift next month.",
      "pkr_amount": 75000,
      "timeline": "immediate",
      "projected_runway_impact_weeks": 2.5,
      "projected_new_runway_months": 4.8,
      "reasoning": "Ranked #3 because combined with actions 1 and 2, this extends runway from 3.2 to 4.8 months — a 50% improvement. Temporary measure — revisit in 30 days.",
      "risk": "Short-term team morale impact. Communicate transparently with team."
    }
  ],
  "combined_impact": {
    "total_pkr_saved_monthly": 300000,
    "runway_before": 3.2,
    "runway_after": 4.8,
    "runway_extension_pct": 50
  }
}
```

### 6.5 Agent 4 — Execution Agent

| Attribute | Detail |
|-----------|--------|
| **Name** | `execution_agent` |
| **Role** | Simulate execution of 4 corrective actions and produce artifacts |
| **Inputs** | `ActionPlan` from Agent 3 + `RiskNarrative` from Agent 2 + `SignalReport` from Agent 1 |
| **Tools** | Twilio WhatsApp API (mock), Mock ERP API, WeasyPrint (PDF), Email template engine, Supabase (audit log) |
| **Outputs** | 4 simulation artifacts + before/after state + complete audit log |

**Reasoning Steps:**
1. Receive action plan → prioritise simulations by impact
2. **Simulation 1 — WhatsApp Alert:** Compose founder alert message with risk summary + top action. Mock Twilio API call. Log request/response.
3. **Simulation 2 — ERP Journal Entry:** Create deferred payment journal entry (debit AP, credit cash). Mock POST to ERP endpoint. Log entry details.
4. **Simulation 3 — Board PDF:** Compile risk narrative + action plan + runway chart into 1-page PDF via WeasyPrint. Save artifact.
5. **Simulation 4 — Vendor Email:** Draft professional payment extension email with vendor name, PKR amount, proposed new date. Render as email preview.
6. Calculate post-action financial projections (3 scenarios: base/optimistic/conservative)
7. Generate complete audit log with timestamps for each simulation
8. Update dashboard state with before/after comparison

**Terminal Condition:** All 4 simulations complete with artifacts generated → return full execution log to UI

**Audit Log Schema:**
```json
{
  "execution_log": [
    {
      "simulation_id": "whatsapp_alert",
      "action": "WhatsApp alert sent to founder",
      "timestamp": "2026-05-16T10:30:45Z",
      "status": "SIMULATED",
      "details": {
        "recipient": "+92-300-1234567",
        "message_preview": "🚨 CRITICAL: ByteFlow runway at 3.2 months. Top action: Defer vendor payments (PKR 180K) for +6 weeks runway. Open Zhenli for full analysis.",
        "api_endpoint": "https://api.twilio.com/whatsapp/send",
        "mock_response": {"sid": "SM_mock_abc123", "status": "queued"}
      }
    },
    {
      "simulation_id": "erp_journal_entry",
      "action": "Deferred payment journal entry created",
      "timestamp": "2026-05-16T10:30:48Z",
      "status": "SIMULATED",
      "details": {
        "entry_date": "2026-05-16",
        "description": "Vendor payment deferral — 30 day extension",
        "debit": {"account": "2100 - Accounts Payable", "amount": 180000},
        "credit": {"account": "1000 - Cash & Bank", "amount": 180000},
        "api_endpoint": "https://erp.mock/api/journal-entries",
        "mock_response": {"entry_id": "JE-2026-0516", "status": "posted"}
      }
    },
    {
      "simulation_id": "board_pdf",
      "action": "Board-ready PDF brief generated",
      "timestamp": "2026-05-16T10:30:52Z",
      "status": "COMPLETED",
      "details": {
        "filename": "ByteFlow_Financial_Brief_Oct2026.pdf",
        "pages": 1,
        "sections": ["Risk Summary", "Action Plan", "Runway Projection"],
        "download_url": "/api/artifacts/board-brief.pdf"
      }
    },
    {
      "simulation_id": "vendor_email",
      "action": "Vendor payment extension email drafted",
      "timestamp": "2026-05-16T10:30:55Z",
      "status": "SIMULATED",
      "details": {
        "to": "accounts@vendorcompany.pk",
        "subject": "Request: 30-Day Payment Extension — ByteFlow Technologies",
        "body_preview": "Dear Accounts Team, We are writing to request a 30-day extension on our outstanding invoice #INV-2026-089 (PKR 180,000)..."
      }
    }
  ],
  "projections": {
    "base_case": {"runway_months": 4.8, "monthly_burn_after": 300000},
    "optimistic": {"runway_months": 5.5, "monthly_burn_after": 250000},
    "conservative": {"runway_months": 4.2, "monthly_burn_after": 350000}
  }
}
```

### 6.6 Agent Communication Flow

```mermaid
sequenceDiagram
    participant U as User/Upload
    participant S as Scanner Agent
    participant N as Narrator Agent
    participant P as Planner Agent
    participant E as Executor Agent
    participant D as Dashboard

    U->>S: Raw document + metadata
    Note over S: Parse → Extract KPIs → Detect 7 signals
    S->>N: SignalReport JSON
    Note over N: Prioritise → Narrate → Quantify PKR impact
    N->>P: RiskNarrative JSON
    Note over P: Generate actions → Rank → Validate for Pakistan context
    P->>E: ActionPlan JSON
    Note over E: Simulate 4 actions → Generate artifacts → Log audit trail
    E->>D: ExecutionLog + Projections + Artifacts
    Note over D: Render before/after dashboard
```

---

## 7. Technical Specifications

### 7.1 Full Technology Stack

| Layer | Technology | Version | Justification |
|-------|-----------|---------|---------------|
| **Agent Orchestration** | Google Antigravity | Latest | Mandatory per hackathon. Manages agent workplans, task plans, reasoning traces. |
| **LLM** | Gemini API | 2.0 Flash | Used within agents for: document understanding, narrative generation, action planning. Fast inference for < 60s pipeline. |
| **Backend Framework** | Python FastAPI | 0.111+ | Async-first, WebSocket support for real-time agent trace streaming, automatic OpenAPI docs. |
| **Agent Workflow** | LangGraph | 0.1+ | State machine for agent handoffs, checkpoint/resume, parallel execution support. |
| **PDF Parsing** | PyMuPDF + pdfplumber | Latest | PyMuPDF for fast text extraction, pdfplumber for table extraction from structured PDFs. |
| **Excel/CSV Parsing** | openpyxl + pandas | Latest | openpyxl for .xlsx reading, pandas for DataFrame operations and CSV parsing. |
| **OCR** | Pytesseract | Latest | OCR for mobile banking screenshots. Fallback to Gemini Vision for complex layouts. |
| **PDF Generation** | WeasyPrint | Latest | HTML-to-PDF for board brief generation. Supports CSS styling for professional output. |
| **Frontend** | Next.js | 14 | React-based, SSR/SSG, API routes, built-in PWA support via next-pwa. |
| **PWA** | next-pwa | 5.6+ | Automatic service worker generation, manifest.json, offline caching. |
| **Styling** | Tailwind CSS | 3.4+ | Utility-first CSS, mobile-first responsive, rapid prototyping for hackathon speed. |
| **Charts** | Recharts | 2.12+ | React-native charting. Area charts for runway, bar charts for waterfall, line for trends. |
| **Animations** | Framer Motion | 11+ | Agent trace animations, card transitions, progress indicators. |
| **Database** | Supabase | Cloud | Mock ERP state, audit log storage, real-time subscriptions for agent trace updates. |
| **WhatsApp Sim** | Twilio API | Mock | Mock API calls — no real messages sent. Logs request/response for simulation proof. |
| **Email Sim** | Resend | Mock | Mock API calls — renders email preview in UI. |
| **Frontend Deploy** | Vercel | Cloud | Zero-config Next.js deployment, automatic HTTPS, global CDN. |
| **Backend Deploy** | Railway | Cloud | Docker-based Python deployment, environment variables, auto-scaling. |
| **Version Control** | GitHub | Cloud | Monorepo: `zhenli-app/` (frontend) + `zhenli-backend/` (backend). |

### 7.2 API Contract — Backend Endpoints

```
POST   /api/v1/analyze
       Body: multipart/form-data { file, company_name, currency }
       Response: { analysis_id }
       Triggers full 4-agent pipeline

GET    /api/v1/analyze/{analysis_id}/status
       Response: { status, current_agent, progress_pct, trace_log[] }

GET    /api/v1/analyze/{analysis_id}/result
       Response: { signal_report, risk_narrative, action_plan, execution_log, projections }

WS     /api/v1/analyze/{analysis_id}/trace
       WebSocket stream: real-time agent reasoning steps

GET    /api/v1/analyze/{analysis_id}/artifacts/board-brief.pdf
       Response: PDF file download

POST   /api/v1/simulate/{analysis_id}/{simulation_type}
       simulation_type: whatsapp | erp | pdf | email
       Response: { simulation_result, artifact_url }
```

### 7.3 Project Structure

```
zhenli/
├── zhenli-app/                    # Next.js frontend
│   ├── public/
│   │   ├── manifest.json          # PWA manifest
│   │   ├── sw.js                  # Service worker
│   │   └── icons/                 # PWA icons (192x192, 512x512)
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx         # Root layout with meta tags
│   │   │   ├── page.tsx           # Upload screen (Screen 1)
│   │   │   ├── trace/page.tsx     # Agent trace panel (Screen 2)
│   │   │   ├── dashboard/page.tsx # Risk dashboard (Screen 3)
│   │   │   ├── actions/page.tsx   # Action center (Screen 4)
│   │   │   └── outcome/page.tsx   # Outcome dashboard (Screen 5)
│   │   ├── components/
│   │   │   ├── upload/            # Drag-drop zone, file validator
│   │   │   ├── trace/             # Agent trace cards, progress bar
│   │   │   ├── dashboard/         # Signal cards, health score, narrative
│   │   │   ├── actions/           # Action cards, simulation previews
│   │   │   ├── outcome/           # Charts, execution log, export
│   │   │   └── mobile/            # Mobile-specific components
│   │   ├── hooks/                 # useAnalysis, useTrace, useSimulation
│   │   ├── lib/                   # API client, WebSocket client
│   │   └── styles/                # Global styles, theme tokens
│   ├── next.config.js             # next-pwa config
│   ├── tailwind.config.js
│   └── package.json
│
├── zhenli-backend/                # Python FastAPI backend
│   ├── app/
│   │   ├── main.py                # FastAPI app entry
│   │   ├── api/
│   │   │   ├── routes.py          # API endpoints
│   │   │   └── websocket.py       # WebSocket trace streaming
│   │   ├── agents/
│   │   │   ├── scanner.py         # Financial Scanner Agent
│   │   │   ├── narrator.py        # Risk Narrator Agent
│   │   │   ├── planner.py         # Action Planner Agent
│   │   │   └── executor.py        # Execution Agent
│   │   ├── parsers/
│   │   │   ├── pdf_parser.py      # PyMuPDF + pdfplumber
│   │   │   ├── excel_parser.py    # openpyxl + pandas
│   │   │   ├── csv_parser.py      # pandas CSV
│   │   │   ├── ocr_parser.py      # Pytesseract
│   │   │   └── text_parser.py     # Raw text parsing
│   │   ├── models/
│   │   │   ├── signals.py         # 7 signal detection algorithms
│   │   │   ├── ratios.py          # Financial ratio calculations
│   │   │   ├── runway.py          # Runway projection model
│   │   │   └── urgency.py         # Urgency classification
│   │   ├── simulations/
│   │   │   ├── whatsapp.py        # Mock Twilio WhatsApp
│   │   │   ├── erp.py             # Mock ERP journal entry
│   │   │   ├── pdf_generator.py   # WeasyPrint board brief
│   │   │   └── email.py           # Mock email draft
│   │   ├── schemas/               # Pydantic models for all data
│   │   └── config.py              # Environment config
│   ├── data/
│   │   ├── demo_scenario_1.json   # ByteFlow Technologies mock data
│   │   └── demo_scenario_2.json   # Zara Home Textiles mock data
│   ├── requirements.txt
│   ├── Dockerfile
│   └── docs/
│       └── PRD-*.md               # These PRD documents
│
└── README.md                      # Hackathon submission README
```

### 7.4 Environment Variables

```env
# Backend
GEMINI_API_KEY=                    # Google Gemini API key
SUPABASE_URL=                      # Supabase project URL
SUPABASE_KEY=                      # Supabase anon key
TWILIO_ACCOUNT_SID=mock            # Mock — no real calls
TWILIO_AUTH_TOKEN=mock             # Mock — no real calls
RESEND_API_KEY=mock                # Mock — no real calls
CORS_ORIGINS=https://zhenli.vercel.app,http://localhost:3000

# Frontend
NEXT_PUBLIC_API_URL=               # Backend API URL
NEXT_PUBLIC_WS_URL=                # Backend WebSocket URL
```
