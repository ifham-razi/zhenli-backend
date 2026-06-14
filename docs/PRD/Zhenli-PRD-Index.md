# Zhenli — Complete PRD Index

> **Your AI CFO — always watching, always acting**  
> AI Seekho 2026 Hackathon — Challenge 1: Autonomous Content-to-Action Agent

---

## PRD Documents (17 Sections across 8 Files)

All PRD files are located in [`zhenli-backend/docs/`](file:///mnt/data/Professional/zhenli/zhenli-backend/docs/)

| # | Sections | File | Key Contents |
|---|----------|------|-------------|
| 1 | §1–3 | [PRD-01-executive-summary.md](file:///mnt/data/Professional/zhenli/zhenli-backend/docs/PRD-01-executive-summary.md) | Executive Summary, Problem Statement, Product Vision & Goals |
| 2 | §4–5 | [PRD-02-personas-features.md](file:///mnt/data/Professional/zhenli/zhenli-backend/docs/PRD-02-personas-features.md) | 3 User Personas, Functional Requirements (FR-1 to FR-7), Non-Functional Requirements |
| 3 | §6–7 | [PRD-03-architecture.md](file:///mnt/data/Professional/zhenli/zhenli-backend/docs/PRD-03-architecture.md) | 4-Agent Antigravity Architecture (full schemas), Tech Stack, API Contracts, Project Structure |
| 4 | §8 | [PRD-04-ui-ux.md](file:///mnt/data/Professional/zhenli/zhenli-backend/docs/PRD-04-ui-ux.md) | 8 Screen Specs (5 web + 3 PWA), Design System, Component IDs, Responsive Breakpoints |
| 5 | §9 | [PRD-05-demos-data.md](file:///mnt/data/Professional/zhenli/zhenli-backend/docs/PRD-05-demos-data.md) | 2 Scripted Demos (ByteFlow P&L + Zara Bank Statement), Sample Data, Demo Timing Script |
| 6 | §10–11 | [PRD-06-team-timeline.md](file:///mnt/data/Professional/zhenli/zhenli-backend/docs/PRD-06-team-timeline.md) | 5-Member Task Matrix, Dependency Graph, Day-by-Day Timeline (16 May → 7 June) |
| 7 | §12–14 | [PRD-07-judging-risks-appendix.md](file:///mnt/data/Professional/zhenli/zhenli-backend/docs/PRD-07-judging-risks-appendix.md) | Judging Criteria Mapping, 14-Item Risk Register, Appendix (Schemas, Trace Examples, PWA Checklist) |
| 8 | §8–10 | [PRD-08-ingestion-security-history.md](file:///mnt/data/Professional/zhenli/zhenli-backend/docs/PRD-08-ingestion-security-history.md) | Automatic Ingestion & Continuous Monitoring, Security Requirements (5 layers + zero-retention model), Historical Data & Continuous Monitoring Intelligence |

---

## Quick Reference

### Security & Data Retention
- **Core Principle:** Delete the document, keep the intelligence.
- **Security Promise:** "Files deleted in seconds. Intelligence retained for 12 months."
- **`scan_history` Table:** Stores only derived intelligence (`health_score`, `urgency`, signal severities, action outcomes) per scan. The original file, raw extracted figures, and any intermediate outputs with raw numbers are permanently deleted immediately.

### The 6-Step Pipeline
```
INGEST → EXTRACT → ANALYSE → RECOMMEND → SIMULATE → SHOW OUTCOME
```

### The 4 Agents
| Agent | Role | Key Output |
|-------|------|-----------|
| Financial Scanner | Parse docs + detect 7 signals | `SignalReport` JSON |
| Risk Narrator | Plain-language CFO briefing | `RiskNarrative` JSON |
| Action Planner | 3 ranked corrective actions in PKR | `ActionPlan` JSON |
| Execution Agent | 4 simulated actions + artifacts | `ExecutionLog` JSON + artifacts |

### The 7 Financial Signals
1. Burn rate acceleration (MoM OPEX > 20%)
2. Gross margin compression (drop > 5pp)
3. Revenue concentration risk (single client > 40%)
4. Expense spike detection (line item > 30%)
5. Runway shortfall (< 6 months)
6. AR aging (> 50% overdue 60+ days)
7. FBR tax liability risk (tax > 60% of cash)

### The 4 Simulations
1. 📱 WhatsApp alert to founder
2. 📊 Mock ERP journal entry
3. 📄 Board-ready PDF brief
4. ✉️ Vendor payment extension email

### Core Demo Metric
> **Runway: 3.2 months → 4.8 months (+50%). Delivered in 60 seconds.**

### Critical Deadlines
| Date | Milestone |
|------|-----------|
| **20 May** | Qualifying round submission (11:59 PM) |
| **5 June** | Final round submission |
| **7 June** | Islamabad pitch day |

---

> [!IMPORTANT]
> **Day 1 blockers:** Data Scientist must deliver `demo_scenario_1.json` by end of 16 May. Demo Lead must deliver wireframes by end of 16 May. These unblock AI Engineer and Fullstack Dev respectively.
