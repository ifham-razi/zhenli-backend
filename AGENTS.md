# AGENTS.md — Zhenli Backend

> **Repo:** `zhenli-backend/`
> **Last Updated:** 16 May 2026
> **Status:** ACTIVE BUILD — AI Seekho 2026 Hackathon

---

## 1. Project Context

**Zhenli** is an autonomous financial intelligence agent for Pakistani SMEs. It reads any financial document — P&L statements, bank statements, QuickBooks exports, mobile banking screenshots — and autonomously detects risks, explains them in plain language, generates a corrective action plan, and simulates execution of those actions. The entire pipeline runs in under 60 seconds with zero human analyst in the loop.

**This repository** (`zhenli-backend/`) is the Python FastAPI backend that powers the 4-agent pipeline. It handles:

- Document upload and parsing (PDF, CSV, Excel, images)
- 4-agent orchestration via Google AgentKit 2.0
- Signal detection, narrative generation, action planning, and action simulation
- Real-time agent trace streaming over WebSocket
- REST API for the Next.js frontend (`zhenli-app/`)

**Hackathon:** AI Seekho 2026 — Challenge 1: Autonomous Content-to-Action Agent
**Platform:** Google Antigravity (mandatory)
**Tagline:** *Your AI CFO — always watching, always acting*

---

## 2. Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend Framework** | Python FastAPI (0.111+) | Async-first API server, WebSocket support, automatic OpenAPI docs |
| **Agent Orchestration** | Google AgentKit 2.0 | Manages agent workplans, task plans, reasoning traces, and handoffs |
| **LLM** | Gemini 2.0 Flash | Document understanding, narrative generation, action planning |
| **PDF Parsing** | pdfplumber + PyMuPDF | Table extraction from structured PDFs + fast text extraction |
| **PDF Generation** | WeasyPrint | HTML-to-PDF rendering for board brief generation |
| **Database** | Supabase | Mock ERP state, audit log storage, real-time subscriptions |
| **Excel/CSV** | openpyxl + pandas | `.xlsx` reading and DataFrame operations |
| **OCR** | Pytesseract | Fallback for mobile banking screenshots |
| **WhatsApp Sim** | Twilio API (mock) | Mock WhatsApp message sending — no real messages |
| **Email Sim** | Resend (mock) | Mock email draft rendering |
| **Schemas** | Pydantic v2 | Input validation and typed data contracts between agents |
| **Testing** | pytest + pytest-asyncio | Unit and integration tests for all agents and endpoints |

---

## 3. Agents — `/src/agents/`

The pipeline runs 4 agents sequentially, each with a defined input contract, output contract, and handoff condition:

```
Upload → [FinancialScannerAgent] → [RiskNarratorAgent] → [ActionPlannerAgent] → [ExecutionAgent] → Dashboard
```

### 3.1 FinancialScannerAgent — `scanner.py`

**Role:** Document ingestion, structured data extraction, signal detection

**Input:** Raw file (PDF/CSV/Excel/Image) + company metadata (name, currency)

**Process:**
1. Detect file type and route to the appropriate parser
2. Extract raw text and tabular data from the document
3. Use Gemini to identify and normalise financial line items (revenue, COGS, OPEX, payroll, etc.)
4. Calculate financial ratios: gross margin, burn rate, runway, AR aging
5. Evaluate each of 7 risk signals against threshold logic
6. Assign severity score (`CRITICAL` / `HIGH` / `MEDIUM` / `LOW`) per signal
7. Package results into `SignalReport` JSON

**7 Risk Signals:**

| # | Signal ID | Signal Name | Threshold | Example |
|---|-----------|-------------|-----------|---------|
| 1 | `burn_rate` | Burn Rate Acceleration | MoM OPEX increase > 20% | 28% MoM → CRITICAL |
| 2 | `margin_compression` | Gross Margin Compression | Margin drop > 5 percentage points | 42% → 31% → CRITICAL |
| 3 | `revenue_concentration` | Revenue Concentration Risk | Top client > 40% of revenue | 28% → NONE |
| 4 | `expense_spike` | Expense Spike Detection | Any expense category up > 30% MoM | Payroll +28% → HIGH |
| 5 | `runway_shortfall` | Runway Shortfall Alert | Cash runway < 6 months | 3.2 months → CRITICAL |
| 6 | `ar_aging` | Accounts Receivable Aging | > 50% of AR overdue 60+ days | 35% → NONE |
| 7 | `fbr_tax_risk` | FBR Tax Liability Risk | Tax due > 60% of cash balance | 11.5% → NONE |

**Output:** `SignalReport` JSON — structured KPIs, 7 signal severity scores, overall health score (0–100)

**Handoff:** All 7 signals evaluated (even if `NONE`) → pass `SignalReport` to `RiskNarratorAgent`

---

### 3.2 RiskNarratorAgent — `narrator.py`

**Role:** Convert detected signals into a plain-English CFO briefing denominated in PKR

**Input:** `SignalReport` JSON from `FinancialScannerAgent`

**Process:**
1. Sort signals by severity (`CRITICAL` first)
2. For each detected signal, compose a plain-language explanation (no accounting jargon)
3. Identify root cause by correlating multiple signals
4. Calculate total PKR impact of all detected risks
5. Project consequence of inaction (months until cash negative)
6. Generate a 3-sentence board-level summary
7. Assign overall urgency classification

**Output:** `RiskNarrative` JSON containing:
- `overall_urgency` — `CRITICAL` / `HIGH` / `MEDIUM` / `LOW`
- `board_summary` — 3-sentence plain-language executive summary
- `signal_narratives[]` — per-signal headline, explanation, root cause, PKR impact, inaction consequence
- `total_monthly_pkr_at_risk` — aggregate PKR amount
- `projected_cash_negative_date` — ISO date when cash runs out

**Handoff:** Narrative complete with all detected signals explained → pass `RiskNarrative` to `ActionPlannerAgent`

---

### 3.3 ActionPlannerAgent — `planner.py`

**Role:** Generate 3 ranked corrective actions with PKR amounts and runway impact projections

**Input:** `RiskNarrative` + `SignalReport` from Agents 1 & 2

**Process:**
1. Identify actionable levers from narrative + signals
2. Query financial action library for applicable corrective actions
3. For each candidate action, calculate: PKR savings, runway extension, feasibility score
4. Rank by highest runway extension per PKR effort
5. Apply Pakistani context filters (FBR deadlines, vendor norms, SME constraints)
6. Validate actions are realistic for a resource-constrained Pakistani SME
7. Generate 3 final ranked actions with full detail

**Output:** `ActionPlan` JSON containing:
- `actions[]` — 3 ranked actions, each with: `title`, `description`, `pkr_amount`, `timeline`, `projected_runway_impact_weeks`, `projected_new_runway_months`, `reasoning`, `risk`
- `combined_impact` — `total_pkr_saved_monthly`, `runway_before`, `runway_after`, `runway_extension_pct`

**Handoff:** 3 actions ranked and validated → pass `ActionPlan` to `ExecutionAgent`

---

### 3.4 ExecutionAgent — `executor.py`

**Role:** Simulate execution of 4 distinct corrective actions and produce artifacts

**Input:** `ActionPlan` + `RiskNarrative` + `SignalReport` from Agents 1–3

**Process:**
1. **Simulation 1 — WhatsApp Alert:** Compose a founder alert message with risk summary and top action. Mock Twilio API call. Log request/response.
2. **Simulation 2 — ERP Journal Entry:** Create a deferred payment journal entry (debit AP, credit Cash). Mock POST to ERP endpoint. Log entry details.
3. **Simulation 3 — Board PDF Brief:** Compile risk narrative + action plan + runway chart into a 1-page PDF via WeasyPrint. Save artifact.
4. **Simulation 4 — Vendor Email:** Draft a professional payment extension email with vendor name, PKR amount, and proposed new date. Render as email preview.
5. Calculate post-action financial projections (base / optimistic / conservative)
6. Generate complete audit log with timestamps for each simulation

**Output:** `ExecutionLog` JSON containing:
- `execution_log[]` — 4 simulation results with `simulation_id`, `action`, `timestamp`, `status`, `details`
- `projections` — `base_case`, `optimistic`, `conservative` runway/burn projections

**Terminal Condition:** All 4 simulations complete with artifacts generated → return full execution log to the frontend

---

## 4. File Structure

```
zhenli-backend/
├── src/
│   ├── agents/                    # 4 agent implementations
│   │   ├── __init__.py
│   │   ├── scanner.py             # FinancialScannerAgent
│   │   ├── narrator.py            # RiskNarratorAgent
│   │   ├── planner.py             # ActionPlannerAgent
│   │   └── executor.py            # ExecutionAgent
│   ├── api/                       # FastAPI routes and WebSocket
│   │   ├── __init__.py
│   │   ├── routes.py              # REST endpoints (/analyze, /status, /result, /simulate)
│   │   └── websocket.py           # WebSocket trace streaming (/trace)
│   └── utils/                     # Shared utilities
│       ├── __init__.py
│       ├── parsers.py             # PDF, CSV, Excel, OCR parsing logic
│       ├── schemas.py             # Pydantic models (SignalReport, RiskNarrative, etc.)
│       ├── signals.py             # 7 signal detection algorithms + thresholds
│       ├── financial.py           # Financial ratio calculations, runway projector
│       ├── pdf_generator.py       # WeasyPrint board brief generation
│       ├── trace_logger.py        # Agent trace logging to /logs/agent_trace.json
│       └── config.py              # Environment config (loads .env)
├── logs/                          # Agent trace output
│   └── agent_trace.json           # Append-only trace log (see Section 6)
├── mock_data/                     # Demo scenario data
│   ├── byteflow_pnl_oct2026.pdf   # Demo Scenario 1 — ByteFlow Technologies (Lahore)
│   ├── byteflow_pnl_oct2026.json  # Pre-parsed mock KPIs for ByteFlow
│   ├── zara_bank_statement.csv    # Demo Scenario 2 — Zara Home Textiles (Karachi)
│   └── zara_bank_statement.json   # Pre-parsed mock KPIs for Zara
├── tests/                         # Test suite
│   ├── __init__.py
│   ├── test_scanner.py            # FinancialScannerAgent tests
│   ├── test_narrator.py           # RiskNarratorAgent tests
│   ├── test_planner.py            # ActionPlannerAgent tests
│   ├── test_executor.py           # ExecutionAgent tests
│   ├── test_routes.py             # API endpoint tests
│   └── test_utils.py              # Utility function tests
├── docs/                          # PRD and documentation
│   ├── PRD-01-executive-summary.md
│   ├── PRD-02-personas-features.md
│   ├── PRD-03-architecture.md
│   ├── PRD-04-ui-ux.md
│   ├── PRD-05-demos-data.md
│   ├── PRD-06-team-timeline.md
│   └── PRD-07-judging-risks-appendix.md
├── AGENTS.md                      # This file
├── requirements.txt
├── Dockerfile
├── .env.example
└── main.py                        # FastAPI app entry point
```

---

## 5. Pakistani Context Rules

These rules apply across **all agents and all outputs**. Violating any of these during development is considered a bug.

### 5.1 Currency

- **All monetary amounts must be in PKR** (Pakistani Rupee). No USD, no generic "currency" fields.
- Format: `PKR 1,800,000` in narratives, raw integers in JSON (`1800000`).

### 5.2 Demo Companies

| Company | Location | Industry | Demo Scenario |
|---------|----------|----------|---------------|
| **ByteFlow Technologies (Pvt.) Ltd.** | Lahore, Punjab | B2B SaaS — developer tools | Scenario 1: Startup P&L Crisis (PRIMARY) |
| **Zara Home Textiles** | Karachi, Sindh | Retail/wholesale home textiles | Scenario 2: Bank Statement Analysis (SECONDARY) |

- ByteFlow is a VC-backed startup (Series A, PKR 50M raised), 18 employees.
- Zara is an established SME, 12 years in business, 8 employees, Meezan Bank (Islamic banking).

### 5.3 Communication Channels

- **WhatsApp is the primary alert channel, NOT Slack.**
  - Pakistani SMEs use WhatsApp as their primary business communication tool.
  - All alert simulations must use WhatsApp (Twilio WhatsApp API mock).
  - Message format: emoji-prefixed, concise, PKR amounts, link to full analysis.

### 5.4 Tax & Regulatory

- **FBR (Federal Board of Revenue) quarterly tax deadlines are Signal 7** (`fbr_tax_risk`).
- FBR fiscal year: July–June.
- Quarterly deadlines: Q1 → 15 Oct, Q2 → 15 Jan, Q3 → 15 Apr, Q4 → 15 Jul.
- Annual return: 30 September.
- Signal triggers when upcoming tax liability exceeds 60% of current cash balance.

### 5.5 Business Norms

- Vendor payment deferral (30 days) is culturally acceptable and standard in Pakistani business.
- Agent narratives must assume the reader has **zero financial background** — no accounting jargon.
- References to Pakistani institutions (SBP, SECP, SMEDA, ICAP) are preferred over international equivalents.

---

## 6. Agent Trace Requirement

Every agent **must** log its reasoning to `/logs/agent_trace.json`. This is a hackathon judging requirement — judges evaluate agentic reasoning quality from these traces.

### 6.1 Log Format

Each agent appends a trace entry with the following structure:

```json
{
  "timestamp": "2026-05-16T10:30:01Z",
  "agent_name": "financial_scanner",
  "step": 1,
  "reasoning": "Detected file type as PDF based on magic bytes and .pdf extension. Routing to pdfplumber parser for table extraction.",
  "input_summary": "Received ByteFlow_PnL_Oct2026.pdf (47KB), company_name=ByteFlow Technologies, currency=PKR",
  "output_summary": "Extracted 847 characters of text, identified 12 financial line items, 3 tables detected"
}
```

### 6.2 Field Definitions

| Field | Type | Description |
|-------|------|-------------|
| `timestamp` | ISO 8601 string | When this step executed |
| `agent_name` | string | One of: `financial_scanner`, `risk_narrator`, `action_planner`, `execution_agent` |
| `step` | integer | Sequential step number within this agent's execution (1-indexed) |
| `reasoning` | string | **Why** the agent made this decision — not just what it did. This is what judges evaluate. |
| `input_summary` | string | Brief summary of what the agent received at this step |
| `output_summary` | string | Brief summary of what this step produced |

### 6.3 Rules

- Every agent must log **at least 5 steps** to demonstrate non-trivial reasoning.
- The `reasoning` field must explain **why**, not just **what**. Bad: `"Calculated runway"`. Good: `"Calculated runway as 3.2 months because cash (PKR 1.92M) divided by monthly burn (PKR 600K) = 3.2. This is below the 6-month CRITICAL threshold."`.
- Traces are **append-only** — never overwrite previous entries.
- The trace log is streamed to the frontend in real-time via the WebSocket at `/api/v1/analyze/{analysis_id}/trace`.
- Use `src/utils/trace_logger.py` for all trace writes — do not write directly to the file.

---

## 7. Code Standards

### 7.1 Input Validation & Error Handling

- **Every endpoint** must validate inputs using Pydantic models.
- Return structured error responses with appropriate HTTP status codes:
  - `400` for invalid input (bad file type, missing fields)
  - `404` for unknown `analysis_id`
  - `422` for validation errors (Pydantic)
  - `500` for internal errors (with sanitised error message — never expose stack traces)
- Wrap all agent execution in try/except blocks. Log errors to the trace log with `reasoning` explaining what failed.

### 7.2 Mock Data Labelling

- **All mock data must be marked with a `# MOCK` comment** at the top of the file or inline with the mock value.
- This includes:
  - Pre-generated JSON responses in `mock_data/`
  - Hardcoded demo values in agent code
  - Mock API responses (Twilio, ERP, Resend)
- Example:
  ```python
  # MOCK — Pre-generated response for Demo Scenario 1
  BYTEFLOW_SIGNAL_REPORT = { ... }
  ```
  ```python
  mock_response = {  # MOCK — Twilio WhatsApp API response
      "sid": "SM_mock_abc123",
      "status": "queued"
  }
  ```

### 7.3 Testing

- **All agents must be tested in `/tests/`** — no exceptions.
- Each agent needs at minimum:
  - A test with valid Demo Scenario 1 (ByteFlow) input → verify correct output structure
  - A test with valid Demo Scenario 2 (Zara) input → verify correct output structure
  - An edge case test (empty file, missing fields, zero values)
- API endpoints need:
  - Happy path tests for each route
  - Error response tests (bad input, missing `analysis_id`)
- Run tests with: `pytest tests/ -v`

### 7.4 General

- Type hints on all function signatures.
- Docstrings on all public functions and classes.
- No hardcoded API keys — all secrets via environment variables.
- Async functions (`async def`) for all endpoint handlers and agent entry points.

---

## 8. Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# Supabase — Database and audit log storage
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key

# Google Gemini — LLM for document understanding and generation
GEMINI_API_KEY=your-gemini-api-key

# Twilio — WhatsApp alert simulation (mock mode)
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
TWILIO_ACCOUNT_SID=your-twilio-account-sid
TWILIO_AUTH_TOKEN=your-twilio-auth-token
```

### Variable Reference

| Variable | Required | Description |
|----------|----------|-------------|
| `SUPABASE_URL` | Yes | Supabase project URL for audit log and mock ERP storage |
| `SUPABASE_KEY` | Yes | Supabase anonymous key (row-level security enabled) |
| `GEMINI_API_KEY` | Yes | Google Gemini API key — used by all 4 agents for LLM calls |
| `TWILIO_WHATSAPP_FROM` | Yes | Twilio WhatsApp sender number (sandbox number for mock mode) |
| `TWILIO_ACCOUNT_SID` | Yes | Twilio account SID — set to `mock` for simulation-only mode |
| `TWILIO_AUTH_TOKEN` | Yes | Twilio auth token — set to `mock` for simulation-only mode |

> **Note:** For hackathon demo, set `TWILIO_ACCOUNT_SID=mock` and `TWILIO_AUTH_TOKEN=mock`. The ExecutionAgent detects `mock` values and skips real API calls, logging simulated responses instead.
