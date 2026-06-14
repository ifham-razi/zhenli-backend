# ZHENLI PRD — Sections 12, 13 & 14: Judging, Risks & Appendix

---

## 12. Judging Criteria Mapping

### 12.1 Google Antigravity Integration (25% weight)

| Feature | How It Scores | Evidence for Judges |
|---------|--------------|-------------------|
| 4-agent orchestration | All agents managed via Antigravity workplans | Agent trace logs (JSON export) |
| Task planning | Each agent has explicit task plan with inputs/outputs | Trace panel shows task plan per agent |
| Reasoning traces | Every decision logged with rationale | Real-time trace panel (Screen 2) |
| Tool usage | Agents use defined tools (parsers, calculators, APIs) | Tool calls visible in trace |
| Handoff logic | Structured handoffs between agents with data contracts | Handoff transitions animated in UI |

### 12.2 Agentic Reasoning & Workflow (20% weight)

| Feature | How It Scores | Evidence for Judges |
|---------|--------------|-------------------|
| Multi-agent architecture | 4 specialised agents, not a single prompt | Architecture diagram in README |
| Traceable decisions | "Classified burn rate as CRITICAL because 28% > 20%" | Reasoning panel in UI |
| Signal prioritisation | Narrator ranks signals by severity | Signal cards ordered by severity |
| Action ranking logic | Planner ranks by runway-extension-per-PKR | Action cards show ranking reasoning |
| Simulation orchestration | Executor runs 4 simulations in priority order | Execution log with timestamps |

### 12.3 Insight & Decision Quality (20% weight)

| Feature | How It Scores | Evidence for Judges |
|---------|--------------|-------------------|
| 7 non-trivial signals | Not summaries — specific financial risk indicators | Signal cards with threshold logic |
| PKR-quantified impact | Every risk has a PKR amount | PKR amounts in narrative and actions |
| Root cause identification | "Payroll grew 28% while revenue stayed flat" | Narrator output explains causality |
| Consequence projection | "Cash negative by January 2027" | Projected date in narrative |
| Pakistani context | FBR deadlines, vendor norms, WhatsApp culture | Throughout all outputs |

### 12.4 Action Simulation & Outcome (15% weight)

| Feature | How It Scores | Evidence for Judges |
|---------|--------------|-------------------|
| 4 distinct simulations | WhatsApp, ERP, PDF, Email (exceeds 3 minimum) | 4 artifact cards in Action Center |
| Mock API calls | Twilio (WhatsApp), ERP endpoint with request/response logs | API logs in execution log |
| Document generation | Real downloadable PDF (board brief) | Download button produces real PDF |
| Dashboard updates | Before/after state changes | Outcome dashboard comparison |
| Execution logs | Timestamped log of all simulations | Execution log table |

### 12.5 Technical Implementation (10% weight)

| Feature | How It Scores | Evidence for Judges |
|---------|--------------|-------------------|
| Full-stack architecture | FastAPI + Next.js + Supabase + Gemini | Architecture in README |
| Real document parsing | PyMuPDF, pdfplumber, openpyxl, Pytesseract | Accepts real PDFs, not hardcoded |
| PWA | Installable, offline-capable, responsive | Demo on phone during pitch |
| WebSocket real-time updates | Agent trace streams live | Trace panel updates in real-time |
| Clean code structure | Monorepo, typed schemas, modular agents | GitHub repository |

### 12.6 Innovation, UX & Demo Clarity (10% weight)

| Feature | How It Scores | Evidence for Judges |
|---------|--------------|-------------------|
| Pakistani SME context | PKR, FBR, SBP, WhatsApp, vendor culture | Throughout the product |
| Plain language narratives | No jargon — founder-readable | Risk narrative output |
| 60-second pipeline | Upload to outcome in under a minute | Live demo timing |
| Agent trace animation | Judges see AI thinking in real-time | Animated trace panel |
| Professional demo | Scripted, rehearsed, timed | 5-minute pitch + live demo |

---

## 13. Risk Register

| # | Risk | Probability | Impact | Mitigation | Owner |
|---|------|------------|--------|------------|-------|
| R1 | Antigravity API unstable or documentation unclear | HIGH | CRITICAL | Start integration Day 1. Build fallback with direct LangGraph if Antigravity fails. Document workarounds. | AI Engineer |
| R2 | Pipeline exceeds 60-second target | MEDIUM | HIGH | Pre-parse demo documents. Cache Gemini responses for demo scenarios. Optimise prompts for speed. | AI Engineer |
| R3 | PDF parsing fails on real-world P&L formats | MEDIUM | HIGH | Use demo-specific parser as primary. Gemini Vision as fallback for unstructured PDFs. Test with 5+ real P&L formats. | AI Engineer |
| R4 | PWA fails to install on iOS Safari | MEDIUM | HIGH | Test on iOS 16+ from Day 3. Ensure manifest and service worker meet Apple requirements. Have web-only fallback. | Fullstack Dev |
| R5 | Gemini API rate limits during demo | LOW | CRITICAL | Cache responses for demo scenarios. Pre-generate all demo outputs as fallback JSON. | AI Engineer |
| R6 | WebSocket connection drops during live demo | MEDIUM | MEDIUM | Implement reconnection logic. Fallback: polling every 2 seconds. Pre-load trace data. | Fullstack Dev |
| R7 | Financial calculations produce wrong results | MEDIUM | HIGH | Unit test every calculation against hand-verified results. Data Scientist validates all numbers. | Data Scientist |
| R8 | Team member unavailable during build week | LOW | HIGH | Cross-train on critical paths. Document all code. AI Engineer and Fullstack Dev can cover each other. | All |
| R9 | Demo laptop fails at Islamabad pitch | LOW | CRITICAL | Bring backup laptop. Pre-record demo video on USB. Have phone with PWA as demo device. | Demo Lead |
| R10 | Vercel/Railway deployment fails on submission day | MEDIUM | CRITICAL | Deploy by Day 4 (19 May), not Day 5. Have backup deployment on Netlify/Fly.io. | Fullstack Dev |
| R11 | OCR quality poor for banking screenshots | HIGH | MEDIUM | Use Gemini Vision instead of Pytesseract for complex layouts. Only support clean screenshots for hackathon. | AI Engineer |
| R12 | Recharts rendering issues on mobile | MEDIUM | MEDIUM | Test charts at 375px from Day 3. Use responsive container config. Simplify mobile chart views. | Fullstack Dev |
| R13 | Supabase free tier limits exceeded | LOW | LOW | Minimal data storage — each analysis is stateless. Only audit logs stored. Monitor usage. | Fullstack Dev |
| R14 | Internet unavailable at Islamabad venue | LOW | CRITICAL | Pre-cache all demo data. Service worker serves cached assets. Backend runs on local machine as backup. | Demo Lead |

---

## 14. Appendix

### 14.1 FBR Tax Calendar (Pakistan FY 2026–27)

| Quarter | Period | Filing Deadline | Relevant For |
|---------|--------|----------------|-------------|
| Q1 | July–September 2026 | 15 October 2026 | Demo Scenario 2 |
| Q2 | October–December 2026 | 15 January 2027 | Demo Scenario 2 |
| Q3 | January–March 2027 | 15 April 2027 | — |
| Q4 | April–June 2027 | 15 July 2027 | — |
| Annual Return | Full year | 30 September 2027 | — |

### 14.2 Pakistani Financial Benchmarks (Signal Thresholds)

| Metric | Healthy (Pakistani SME) | Warning | Critical | Source |
|--------|------------------------|---------|----------|--------|
| Gross margin (services) | > 50% | 35–50% | < 35% | ICAP SME benchmarks |
| Gross margin (retail) | > 30% | 20–30% | < 20% | SMEDA sector reports |
| Monthly burn rate growth | < 5% | 5–15% | > 15% | Startup ecosystem data |
| Cash runway | > 12 months | 6–12 months | < 6 months | VC industry standard |
| AR aging (60+ days) | < 20% | 20–40% | > 40% | ICAP audit guidelines |
| Revenue concentration | < 20% | 20–35% | > 35% | Business risk frameworks |
| Tax-to-cash ratio | < 30% | 30–50% | > 50% | FBR compliance data |

### 14.3 Agent Trace Log Example (JSON)

```json
{
  "analysis_id": "bf-oct-2026",
  "pipeline_start": "2026-05-16T10:30:00Z",
  "pipeline_end": "2026-05-16T10:30:58Z",
  "total_duration_seconds": 58,
  "agents": [
    {
      "agent_name": "financial_scanner",
      "status": "complete",
      "start_time": "2026-05-16T10:30:00Z",
      "end_time": "2026-05-16T10:30:18Z",
      "duration_seconds": 18,
      "reasoning_steps": [
        {"step": 1, "action": "Detected file type: PDF", "timestamp": "2026-05-16T10:30:01Z"},
        {"step": 2, "action": "Extracted text via PyMuPDF — 847 characters", "timestamp": "2026-05-16T10:30:03Z"},
        {"step": 3, "action": "Identified document type: Profit & Loss Statement", "timestamp": "2026-05-16T10:30:05Z"},
        {"step": 4, "action": "Parsed line items: Revenue PKR 2.8M, COGS PKR 1.93M, OPEX PKR 2.6M", "timestamp": "2026-05-16T10:30:08Z"},
        {"step": 5, "action": "Calculated gross margin: 31.0% (prior: 42.0%)", "timestamp": "2026-05-16T10:30:10Z"},
        {"step": 6, "action": "Calculated runway: PKR 1.92M / PKR 600K = 3.2 months", "timestamp": "2026-05-16T10:30:12Z"},
        {"step": 7, "action": "Signal evaluation: burn_rate=CRITICAL(28%), margin=CRITICAL(11pp), runway=CRITICAL(3.2mo)", "timestamp": "2026-05-16T10:30:15Z"},
        {"step": 8, "action": "Health score: 28/100. Handoff → Risk Narrator Agent", "timestamp": "2026-05-16T10:30:18Z"}
      ],
      "tools_used": ["pymupdf", "pdfplumber", "financial_ratio_calculator", "signal_detector"],
      "output_summary": "3 of 7 signals detected. Health score: 28. Severity: CRITICAL."
    },
    {
      "agent_name": "risk_narrator",
      "status": "complete",
      "start_time": "2026-05-16T10:30:18Z",
      "end_time": "2026-05-16T10:30:32Z",
      "duration_seconds": 14,
      "reasoning_steps": [
        {"step": 1, "action": "Received 3 CRITICAL signals from Scanner Agent", "timestamp": "2026-05-16T10:30:19Z"},
        {"step": 2, "action": "Priority order: runway_shortfall > burn_rate > margin_compression", "timestamp": "2026-05-16T10:30:20Z"},
        {"step": 3, "action": "Root cause: payroll increase (PKR 1.4M→1.8M) without revenue growth", "timestamp": "2026-05-16T10:30:22Z"},
        {"step": 4, "action": "PKR impact: PKR 600K monthly deficit = PKR 7.2M annualised", "timestamp": "2026-05-16T10:30:24Z"},
        {"step": 5, "action": "Inaction projection: cash negative by 28 January 2027", "timestamp": "2026-05-16T10:30:26Z"},
        {"step": 6, "action": "Generated board summary (3 sentences, plain language)", "timestamp": "2026-05-16T10:30:30Z"},
        {"step": 7, "action": "Overall urgency: CRITICAL. Handoff → Action Planner Agent", "timestamp": "2026-05-16T10:30:32Z"}
      ],
      "tools_used": ["gemini_api", "pkr_impact_calculator", "urgency_classifier"],
      "output_summary": "CRITICAL urgency. Board summary generated. PKR 600K monthly risk."
    },
    {
      "agent_name": "action_planner",
      "status": "complete",
      "start_time": "2026-05-16T10:30:32Z",
      "end_time": "2026-05-16T10:30:42Z",
      "duration_seconds": 10,
      "reasoning_steps": [
        {"step": 1, "action": "Identified 5 candidate actions from financial action library", "timestamp": "2026-05-16T10:30:33Z"},
        {"step": 2, "action": "Ranked by runway extension per PKR: vendor deferral > SaaS audit > spending freeze > hiring freeze > revenue acceleration", "timestamp": "2026-05-16T10:30:36Z"},
        {"step": 3, "action": "Selected top 3. Validated against Pakistani SME context (FBR Q2 not imminent, vendor deferral culturally acceptable)", "timestamp": "2026-05-16T10:30:38Z"},
        {"step": 4, "action": "Projected combined impact: runway 3.2mo → 4.8mo (+50%)", "timestamp": "2026-05-16T10:30:40Z"},
        {"step": 5, "action": "Handoff → Execution Agent", "timestamp": "2026-05-16T10:30:42Z"}
      ],
      "tools_used": ["gemini_api", "financial_action_library", "runway_projector"],
      "output_summary": "3 ranked actions. Combined runway extension: +50% (3.2→4.8 months)."
    },
    {
      "agent_name": "execution_agent",
      "status": "complete",
      "start_time": "2026-05-16T10:30:42Z",
      "end_time": "2026-05-16T10:30:58Z",
      "duration_seconds": 16,
      "reasoning_steps": [
        {"step": 1, "action": "Simulation 1: WhatsApp alert composed and mock-sent via Twilio API", "timestamp": "2026-05-16T10:30:45Z"},
        {"step": 2, "action": "Simulation 2: ERP journal entry created — debit AP PKR 180K, credit Cash PKR 180K", "timestamp": "2026-05-16T10:30:48Z"},
        {"step": 3, "action": "Simulation 3: Board PDF generated via WeasyPrint — 1 page, 3 sections", "timestamp": "2026-05-16T10:30:52Z"},
        {"step": 4, "action": "Simulation 4: Vendor payment extension email drafted", "timestamp": "2026-05-16T10:30:55Z"},
        {"step": 5, "action": "Updated projections: base=4.8mo, optimistic=5.5mo, conservative=4.2mo", "timestamp": "2026-05-16T10:30:57Z"},
        {"step": 6, "action": "Pipeline complete. All 4 artifacts generated. Audit log finalised.", "timestamp": "2026-05-16T10:30:58Z"}
      ],
      "tools_used": ["twilio_whatsapp_mock", "erp_mock_api", "weasyprint", "email_template_engine", "supabase_audit_log"],
      "output_summary": "4/4 simulations complete. All artifacts generated. Total pipeline: 58 seconds."
    }
  ]
}
```

### 14.4 API Request/Response Examples

**POST /api/v1/analyze**
```bash
curl -X POST https://api.zhenli.app/api/v1/analyze \
  -F "file=@ByteFlow_PnL_Oct2026.pdf" \
  -F "company_name=ByteFlow Technologies" \
  -F "currency=PKR"
```
Response:
```json
{"analysis_id": "bf-oct-2026", "status": "processing", "trace_ws": "wss://api.zhenli.app/api/v1/analyze/bf-oct-2026/trace"}
```

**GET /api/v1/analyze/{id}/status**
```json
{
  "analysis_id": "bf-oct-2026",
  "status": "processing",
  "current_agent": "risk_narrator",
  "progress_pct": 45,
  "agents_completed": ["financial_scanner"],
  "agents_pending": ["action_planner", "execution_agent"]
}
```

**GET /api/v1/analyze/{id}/result**
Returns combined output from all 4 agents — `signal_report` + `risk_narrative` + `action_plan` + `execution_log` + `projections` (schemas defined in Section 6).

### 14.5 Pydantic Schema Definitions

```python
from pydantic import BaseModel
from typing import List, Optional
from enum import Enum
from datetime import datetime

class Severity(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    NONE = "NONE"

class Timeline(str, Enum):
    IMMEDIATE = "immediate"
    THIS_WEEK = "this_week"
    THIS_MONTH = "this_month"

class Signal(BaseModel):
    id: str
    name: str
    detected: bool
    value: float
    threshold: float
    severity: Severity
    detail: Optional[str] = None

class KPIs(BaseModel):
    revenue: float
    cogs: float
    gross_profit: float
    gross_margin_pct: float
    prior_gross_margin_pct: Optional[float]
    total_opex: float
    payroll: float
    prior_payroll: Optional[float]
    net_income: float
    cash_balance: float
    monthly_burn: float
    runway_months: float
    accounts_receivable: Optional[float]
    ar_overdue_60_plus_pct: Optional[float]
    top_client_revenue_pct: Optional[float]
    fbr_quarterly_tax_due: Optional[float]

class SignalReport(BaseModel):
    company_name: str
    currency: str = "PKR"
    period: str
    kpis: KPIs
    signals: List[Signal]
    overall_health_score: int
    timestamp: datetime

class SignalNarrative(BaseModel):
    signal_id: str
    severity: Severity
    headline: str
    explanation: str
    root_cause: str
    pkr_impact: float
    inaction_consequence: str

class RiskNarrative(BaseModel):
    overall_urgency: Severity
    health_score: int
    board_summary: str
    signal_narratives: List[SignalNarrative]
    total_monthly_pkr_at_risk: float
    projected_cash_negative_date: Optional[str]

class Action(BaseModel):
    rank: int
    title: str
    description: str
    pkr_amount: float
    timeline: Timeline
    projected_runway_impact_weeks: float
    projected_new_runway_months: float
    reasoning: str
    risk: str

class CombinedImpact(BaseModel):
    total_pkr_saved_monthly: float
    runway_before: float
    runway_after: float
    runway_extension_pct: float

class ActionPlan(BaseModel):
    actions: List[Action]
    combined_impact: CombinedImpact

class SimulationResult(BaseModel):
    simulation_id: str
    action: str
    timestamp: datetime
    status: str  # "SIMULATED" or "COMPLETED"
    details: dict

class Projections(BaseModel):
    base_case: dict  # {"runway_months": float, "monthly_burn_after": float}
    optimistic: dict
    conservative: dict

class ExecutionLog(BaseModel):
    execution_log: List[SimulationResult]
    projections: Projections

class AnalysisResult(BaseModel):
    analysis_id: str
    signal_report: SignalReport
    risk_narrative: RiskNarrative
    action_plan: ActionPlan
    execution_log: ExecutionLog
```

### 14.6 PWA Checklist

| # | Requirement | Implementation | Status |
|---|------------|---------------|--------|
| 1 | manifest.json with name, icons, theme | `/public/manifest.json` | TODO |
| 2 | Service worker registration | next-pwa auto-generates | TODO |
| 3 | Icons: 192x192 and 512x512 PNG | `/public/icons/` | TODO |
| 4 | `display: standalone` | manifest.json | TODO |
| 5 | `theme_color` and `background_color` | `#0F172A` | TODO |
| 6 | Viewport meta tag | `<meta name="viewport" content="width=device-width, initial-scale=1">` | TODO |
| 7 | Apple touch icon | `<link rel="apple-touch-icon">` | TODO |
| 8 | HTTPS (required for service worker) | Vercel auto-HTTPS | TODO |
| 9 | Offline fallback page | Service worker cache | TODO |
| 10 | Install prompt handling | `beforeinstallprompt` event | TODO |

---

## End of PRD

This document is structured across 7 files in `zhenli-backend/docs/`:

1. `PRD-01-executive-summary.md` — Sections 1–3
2. `PRD-02-personas-features.md` — Sections 4–5
3. `PRD-03-architecture.md` — Sections 6–7
4. `PRD-04-ui-ux.md` — Section 8
5. `PRD-05-demos-data.md` — Section 9
6. `PRD-06-team-timeline.md` — Sections 10–11
7. `PRD-07-judging-risks-appendix.md` — Sections 12–14 (this file)

**Total PRD: 14 sections, fully actionable, zero ambiguity.**
