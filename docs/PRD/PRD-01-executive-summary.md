# ZHENLI — Product Requirements Document

> **Version:** 1.0 | **Date:** 16 May 2026 | **Status:** ACTIVE BUILD  
> **Product:** Zhenli — Autonomous Financial Intelligence Agent  
> **Challenge:** AI Seekho 2026 Hackathon — Challenge 1: Autonomous Content-to-Action Agent  
> **Platform:** Google Antigravity (mandatory)  
> **Tagline:** *Your AI CFO — always watching, always acting*

---

## Table of Contents (Full PRD)

| Section | Document | Status |
|---------|----------|--------|
| 1. Executive Summary | `PRD-01-executive-summary.md` | ✅ This file |
| 2. Problem Statement & Market Opportunity | `PRD-01-executive-summary.md` | ✅ This file |
| 3. Product Vision & Goals | `PRD-01-executive-summary.md` | ✅ This file |
| 4. User Personas | `PRD-02-personas-features.md` | ✅ |
| 5. Core Features & Requirements | `PRD-02-personas-features.md` | ✅ |
| 6. Google Antigravity Architecture | `PRD-03-architecture.md` | ✅ |
| 7. Technical Specifications | `PRD-03-architecture.md` | ✅ |
| 8. UI/UX Specifications | `PRD-04-ui-ux.md` | ✅ |
| 9. Demo Scenarios | `PRD-05-demos-data.md` | ✅ |
| 10. Team Roles & Task Matrix | `PRD-06-team-timeline.md` | ✅ |
| 11. Build Timeline | `PRD-06-team-timeline.md` | ✅ |
| 12. Judging Criteria Mapping | `PRD-07-judging-risks-appendix.md` | ✅ |
| 13. Risk Register | `PRD-07-judging-risks-appendix.md` | ✅ |
| 14. Appendix | `PRD-07-judging-risks-appendix.md` | ✅ |

---

## 1. Executive Summary

### What is Zhenli?

Zhenli is an **Autonomous Financial Intelligence Agent** that reads any financial document — P&L statements, bank statements, QuickBooks/Xero exports, or even mobile banking screenshots — and autonomously:

1. **Detects** the 7 critical financial risk signals that predict business failure
2. **Narrates** each risk in plain language a non-financial founder can understand
3. **Generates** a prioritised corrective action plan denominated in PKR
4. **Simulates** execution of 4 distinct corrective actions (WhatsApp alert, ERP journal entry, board PDF brief, vendor email draft)
5. **Visualises** the before/after financial state with runway projections

All of this happens in **under 60 seconds**, with **zero human analyst in the loop**.

### Core Metric

| Metric | Before Zhenli | After Zhenli | Impact |
|--------|---------------|--------------|--------|
| Cash runway | 3.2 months | 4.8 months | +50% extension |
| Time to crisis detection | 2–4 weeks (manual review) | 60 seconds | 99.9% faster |
| Cost of CFO advisory | PKR 150K–300K/month | PKR 0 (AI agent) | 100% cost reduction |
| Action plan delivery | 3–5 business days | Instant | Same-session |

### Why This Wins the Hackathon

Zhenli is purpose-built to score maximum points across all 6 judging criteria:

| Criterion (Weight) | How Zhenli Scores |
|---------------------|-------------------|
| **Antigravity Integration (25%)** | 4 specialised agents orchestrated end-to-end via Antigravity with full trace logging |
| **Agentic Reasoning (20%)** | Multi-agent pipeline with traceable decision-making, handoffs, and reasoning panels visible to judges |
| **Insight Quality (20%)** | 7 non-trivial financial signals with PKR-quantified impact — not generic summaries |
| **Action Simulation (15%)** | 4 distinct simulated actions: WhatsApp, ERP, PDF, Email — all with artifacts |
| **Technical Implementation (10%)** | Full-stack: FastAPI + Next.js PWA + Supabase + Gemini + real parsing (PDF/Excel/OCR) |
| **Innovation & UX (10%)** | Pakistani SME context, PKR-native, FBR-aware, WhatsApp-first, installable PWA |

### Hackathon Requirements Compliance Matrix

| # | Requirement | Zhenli Implementation | Status |
|---|-------------|----------------------|--------|
| 1 | Content ingestion (unstructured) | PDF, Excel, CSV, Image (OCR), pasted text | ✅ CRITICAL |
| 2 | Insight extraction (non-trivial) | 7 financial risk signals with severity scoring | ✅ CRITICAL |
| 3 | Impact analysis | PKR-quantified consequences, urgency classification | ✅ CRITICAL |
| 4 | Action generation | 3 ranked corrective actions with timelines | ✅ CRITICAL |
| 5 | Action simulation (3+ distinct) | 4 simulations: WhatsApp, ERP, PDF, Email | ✅ CRITICAL |
| 6 | Outcome visualisation | Before/after dashboard, waterfall charts, execution logs | ✅ CRITICAL |
| 7 | Agentic workflow | 4 agents with traceable reasoning via Antigravity | ✅ CRITICAL |
| 8 | Working prototype (mobile) | Next.js PWA — installable, offline-capable, responsive | ✅ CRITICAL |
| 9 | Demo video (3–5 min) | Scripted for both demo scenarios | ✅ CRITICAL |
| 10 | Agent trace logs | Antigravity workplan, task plan, reasoning steps exported | ✅ CRITICAL |
| 11 | README documentation | Architecture, APIs, Antigravity usage, assumptions | ✅ CRITICAL |

---

## 2. Problem Statement & Market Opportunity

### The Problem

**80% of Pakistani SMEs operate without a CFO, accountant, or any structured financial oversight.**

The consequences are predictable and devastating:

- **42% of Pakistani startups** fail within their first 3 years, with cash mismanagement cited as the #1 cause (LUMS/P@SHA Startup Ecosystem Report 2024)
- **Average SME** discovers a cash crisis **3–6 weeks** after the underlying signals first appear in their financials
- **FBR compliance failures** cost Pakistani businesses an estimated **PKR 2.3 billion** annually in penalties and interest (FBR Annual Report 2024-25)
- Financial advisory services cost **PKR 150K–300K/month** — prohibitive for a startup burning PKR 2–4M/month

### Why Current Solutions Fail Pakistani SMEs

| Solution | Why It Fails for Pakistani SMEs |
|----------|-------------------------------|
| **QuickBooks/Xero** | Records transactions but doesn't analyse risk. No Pakistani context (FBR, SBP). PKR support is bolted-on, not native. |
| **Manual accountant** | Reviews monthly/quarterly — too slow for real-time risk detection. Can't simulate corrective actions. |
| **Mosaic/Pry/Runway** | Built for US VC-backed startups. Assumes USD, US tax law, US banking. Zero relevance to Pakistani SME context. |
| **Excel spreadsheets** | 73% of Pakistani SMEs use Excel for finances (SMEDA survey). No automated signal detection. Human error rate ~18%. |
| **WhatsApp groups** | Founders share financial concerns in informal WhatsApp groups with friends. No structured analysis. |

### The Zhenli Insight

Pakistani founders don't need another accounting tool. They need an **autonomous agent** that:

1. Accepts the messy financial documents they already have (PDFs from accountants, Excel files from QuickBooks, screenshots from JazzCash/Easypaisa)
2. Understands Pakistani financial context (FBR quarterly deadlines, SBP rate changes, seasonal revenue patterns)
3. Speaks plain language (not accounting jargon)
4. Tells them exactly what to do — in PKR, with deadlines, ranked by impact
5. Executes the first response actions automatically

### Market Opportunity

| Segment | Size (Pakistan) | Zhenli Relevance |
|---------|-----------------|------------------|
| Registered SMEs | 5.2 million (SMEDA 2025) | Primary market — no financial oversight |
| Active startups | ~3,500 (P@SHA 2025) | High-value early adopters |
| Accounting firms | ~12,000 practices (ICAP/ICMAP) | Channel partners — serve 50+ clients each |
| Freelancers/solopreneurs | ~2.1 million (PBS 2025) | Future expansion — basic cash flow tracking |

**Serviceable addressable market (SAM):** ~50,000 SMEs and startups actively using digital financial tools = **PKR 6B annual market** at PKR 10K/month SaaS pricing.

---

## 3. Product Vision & Goals

### Vision Statement

> In 3 years, every Pakistani SME with PKR 1M+ annual revenue uses Zhenli as their autonomous financial watchdog — catching risks before they become crises, and executing corrective actions before founders even know there's a problem.

### Hackathon Goals (May–June 2026)

| # | Goal | Success Criteria | Priority |
|---|------|-----------------|----------|
| G1 | Working end-to-end pipeline | Upload document → 6-step agent pipeline → outcome dashboard in < 60 seconds | CRITICAL |
| G2 | 4-agent Antigravity orchestration | All 4 agents functional with trace logging visible to judges | CRITICAL |
| G3 | 7 financial signal detection | All 7 signals correctly detected in Demo Scenario 1 with accurate severity scores | CRITICAL |
| G4 | 4 action simulations | WhatsApp, ERP, PDF, Email — all 4 produce visible artifacts | CRITICAL |
| G5 | Before/after outcome dashboard | Runway chart shows 3.2 → 4.8 month improvement with 3-scenario model | CRITICAL |
| G6 | PWA mobile experience | Installable on Android Chrome, offline-capable, responsive at 375px+ | CRITICAL |
| G7 | Agent trace panel | Real-time reasoning display during demo showing judge-visible decision flow | CRITICAL |
| G8 | Demo Scenario 1 complete | ByteFlow Technologies P&L analysis — fully scripted and rehearsed | CRITICAL |
| G9 | Demo Scenario 2 complete | Zara Home Textiles bank statement — fully scripted and rehearsed | HIGH |
| G10 | Demo video (3–5 min) | Professional recording showing full pipeline with voiceover | CRITICAL |
| G11 | README & documentation | Complete architecture docs, Antigravity usage, setup instructions | CRITICAL |
| G12 | Pitch deck (10 slides) | Compelling narrative for Islamabad presentation | HIGH |
| G13 | Live demo readiness | Rehearsed 10+ times, backup plan for failures | HIGH |

### Product Principles

1. **Autonomous First** — The system should require zero human intervention from document upload to action simulation. The founder uploads; Zhenli does everything else.

2. **Pakistani Context Native** — Every output is in PKR. Every recommendation considers FBR deadlines, SBP regulations, and Pakistani business norms (vendor payment deferral culture, WhatsApp as primary business communication).

3. **Plain Language Always** — No accounting jargon. A 25-year-old first-time founder with no finance background should understand every word of the risk narrative.

4. **Show, Don't Tell** — Instead of saying "you should contact vendors about payment deferral," Zhenli drafts the actual email. Instead of saying "alert your co-founder," Zhenli sends the actual WhatsApp message.

5. **Traceable Reasoning** — Every agent decision is logged and visible. Judges (and users) can see exactly why each risk was flagged, why each action was recommended, and how each simulation was executed.

6. **Speed Over Perfection** — For the hackathon, a working 80% solution in 60 seconds beats a perfect solution that takes 5 minutes. Optimise for demo impact.

### Non-Goals (Explicitly Out of Scope for Hackathon)

| Out of Scope | Reason |
|-------------|--------|
| Real WhatsApp/email sending | Simulation only — no real API calls to external services |
| Multi-currency support | PKR only for hackathon |
| User authentication/accounts | Single-user demo mode |
| Historical data storage | Each analysis is stateless |
| Real ERP integration | Mock ERP entries only |
| Urdu language support | English only for hackathon |
| Real-time bank feed integration | Manual upload only |
| Multi-company portfolio view | Single company per analysis |
