# ZHENLI PRD — Sections 10 & 11: Team Roles & Build Timeline

---

## 10. Team Roles & Task Matrix

### 10.1 Member 1 — AI Engineer

**Primary:** Google Antigravity agent development

| Task | Deliverable | Deadline | Depends On | Priority | Status
|------|------------|----------|------------|----------|
| Set up Antigravity workspace + project | Working Antigravity project | 16 May | None | CRITICAL | DONE
| Build Financial Scanner Agent (parse + detect) | `scanner.py` with all 7 signal detection | 17 May | Mock data from DS | CRITICAL |
| Build Risk Narrator Agent (narrative gen) | `narrator.py` with Gemini integration | 17 May | Scanner agent | CRITICAL |
| Build Action Planner Agent (ranked actions) | `planner.py` with PKR calculations | 18 May | Narrator agent | CRITICAL |
| Build Execution Agent (4 simulations) | `executor.py` with all 4 simulation artifacts | 18 May | Planner agent | CRITICAL |
| Implement agent-to-agent handoff logic | Working pipeline end-to-end | 18 May | All agents | CRITICAL |
| Build agent trace logging system | Real-time trace output to WebSocket | 18 May | Pipeline | CRITICAL |
| Connect agents to Gemini API | LLM reasoning in all agents | 17 May | API key | CRITICAL |
| Test full pipeline with Demo Scenario 1 | Pipeline produces correct output | 19 May | Mock data | CRITICAL |
| Test full pipeline with Demo Scenario 2 | Pipeline produces correct output | 21 May | Mock data 2 | HIGH |
| Generate Antigravity trace logs for submission | Exportable JSON trace file | 20 May | Working pipeline | CRITICAL |

### 10.2 Member 2 — Data Scientist

**Primary:** Financial intelligence models and data

| Task | Deliverable | Deadline | Depends On | Priority |
|------|------------|----------|------------|----------|
| Build financial ratio calculation library | `ratios.py` (current, quick, D/E, margins) | 16 May | None | CRITICAL |
| Build 7-signal detection algorithms | `signals.py` with threshold logic | 17 May | Ratio library | CRITICAL |
| Build runway projection model (3 scenarios) | `runway.py` with base/opt/conservative | 18 May | Signal detection | CRITICAL |
| Build PKR impact quantification model | Impact calculator per signal | 17 May | Signal detection | CRITICAL |
| Build urgency classification scoring | `urgency.py` with CRITICAL/HIGH/MED/LOW | 17 May | Signal detection | CRITICAL |
| Generate mock data — Demo Scenario 1 | `demo_scenario_1.json` (ByteFlow) | **16 May** | None | **BLOCKER** |
| Generate mock data — Demo Scenario 2 | `demo_scenario_2.json` (Zara Textiles) | 17 May | None | CRITICAL |
| Research Pakistani industry benchmarks | Benchmark document with sources | 18 May | None | HIGH |
| Build FBR tax calendar (hardcoded dates) | FBR quarterly dates for FY2026-27 | 17 May | None | HIGH |
| Validate financial calculation accuracy | Test results document | 19 May | All models | CRITICAL |

### 10.3 Member 3 — Fullstack Developer

**Primary:** Web dashboard + PWA + simulation engine

| Task | Deliverable | Deadline | Depends On | Priority | Status
|------|------------|----------|------------|----------|
| Set up Next.js project with Tailwind CSS | Working dev server | 16 May | None | CRITICAL | DONE
| Build Upload Screen (Screen 1) | Drag-drop, validation, API call | 17 May | API contract from AIE | CRITICAL |
| Build Agent Trace Panel (Screen 2) | WebSocket feed, animated progress | 18 May | Trace API from AIE | CRITICAL |
| Build Risk Dashboard (Screen 3) | Health score, 7 cards, narrative | 18 May | Result API from AIE | CRITICAL |
| Build Action Center (Screen 4) | Action cards, simulation triggers | 19 May | Simulation API from AIE | CRITICAL |
| Build Outcome Dashboard (Screen 5) | Recharts runway/waterfall, exec log | 19 May | Projection data from AIE | CRITICAL |
| Build mock simulation API responses | Mock WhatsApp/ERP/Email previews | 18 May | None | CRITICAL |
| Set up Supabase for audit log | Working Supabase connection | 17 May | None | HIGH |
| Configure PWA manifest + icons | `manifest.json`, 192/512 icons | 19 May | None | CRITICAL |
| Implement service worker (next-pwa) | Offline support, installability | 19 May | Manifest | CRITICAL |
| Mobile responsive design (375px+) | All screens responsive | 19 May | All screens built | CRITICAL |
| Test PWA install on Android + iOS | Installation verified on both | 20 May | PWA config | CRITICAL |
| Deploy to Vercel (frontend) | Production URL | 20 May | All screens | CRITICAL |
| Deploy to Railway (backend) | Production API URL | 20 May | Backend complete | CRITICAL |

### 10.4 Member 4 — Research & Documentation

**Primary:** Research, pitch deck, README, submission docs

| Task | Deliverable | Deadline | Depends On | Priority |
|------|------------|----------|------------|----------|
| Download Pakistan financial benchmark data | Research document | 17 May | None | HIGH |
| Write README (architecture, APIs, setup) | `README.md` first draft | 18 May | Architecture from AIE | CRITICAL |
| Write system architecture document | Architecture diagrams | 18 May | Architecture from AIE | HIGH |
| Prepare submission checklist | Checklist document | 19 May | Hackathon rules review | CRITICAL |
| Build pitch deck (10 slides) | `Zhenli_Pitch.pptx` | 25 May | Working prototype | HIGH |
| Write 5-minute pitch script | Script document | 28 May | Pitch deck | HIGH |
| Prepare Q&A answer bank (10 questions) | Q&A document | 28 May | Full understanding of product | HIGH |
| Document demo scenarios for submission | Demo scenario document | 19 May | Demo data from DS | CRITICAL |
| Research competitor landscape | Competitive analysis | 25 May | None | MEDIUM |

### 10.5 Member 5 — Demo & Presentation Lead

**Primary:** Demo video, live presentation, mobile UX

| Task | Deliverable | Deadline | Depends On | Priority |
|------|------------|----------|------------|----------|
| Design user flow (web + PWA) | User flow diagrams | 16 May | PRD | CRITICAL |
| Create wireframes for all 8 screens | Wireframe document | **16 May** | PRD | **BLOCKER** |
| Coordinate with Fullstack Dev on UX | Ongoing UX feedback | 17–19 May | Wireframes | HIGH |
| Record 3–5 min demo video | Demo video first cut | 1 June | Working prototype (25 May) | CRITICAL |
| Edit demo video (voiceover + captions) | Final demo video | 4 June | First cut | CRITICAL |
| Rehearse live pitch (10+ times) | Rehearsal log | 5 June | Pitch script | CRITICAL |
| Prepare live demo script | Live demo script | 28 May | Working prototype | HIGH |
| Design opening hook for pitch | Opening statement | 25 May | None | HIGH |
| Test PWA on Android Chrome + iOS Safari | Test results | 5 June | Deployed PWA | CRITICAL |

### 10.6 Dependency Graph

```mermaid
graph LR
    DS_MockData["DS: Mock Data (16 May)"] --> AIE_Scanner["AIE: Scanner Agent (17 May)"]
    AIE_Scanner --> AIE_Narrator["AIE: Narrator Agent (17 May)"]
    AIE_Narrator --> AIE_Planner["AIE: Planner Agent (18 May)"]
    AIE_Planner --> AIE_Executor["AIE: Executor Agent (18 May)"]
    
    AIE_Scanner --> FSD_Upload["FSD: Upload Screen (17 May)"]
    AIE_Executor --> FSD_Trace["FSD: Trace Panel (18 May)"]
    AIE_Executor --> FSD_Dashboard["FSD: Risk Dashboard (18 May)"]
    AIE_Executor --> FSD_Actions["FSD: Action Center (19 May)"]
    AIE_Executor --> FSD_Outcome["FSD: Outcome Dashboard (19 May)"]
    
    DPL_Wireframes["DPL: Wireframes (16 May)"] --> FSD_Upload
    
    FSD_Outcome --> RD_README["RD: README (18 May)"]
    AIE_Executor --> RD_README
    
    FSD_Outcome --> DPL_DemoVideo["DPL: Demo Video (1 Jun)"]
    RD_README --> RD_Submission["RD: Submission Package (4 Jun)"]
```

**Legend:** DS = Data Scientist, AIE = AI Engineer, FSD = Fullstack Dev, RD = Research & Docs, DPL = Demo & Presentation Lead

---

## 11. Build Timeline

### Week 1: BUILD MVP (16–20 May) — QUALIFYING ROUND

#### Day 1 — Friday 16 May

| Time | Member | Task | Deliverable |
|------|--------|------|-------------|
| Morning | AI Engineer | Set up Antigravity workspace, GitHub repos, project structure | Working project skeleton |
| Morning | Data Scientist | Build ratio library + generate Demo Scenario 1 mock data | `ratios.py` + `demo_scenario_1.json` |
| Morning | Fullstack Dev | Init Next.js + Tailwind, set up project structure, Supabase | Dev server running |
| Morning | Demo Lead | Create wireframes for all 8 screens | Wireframe PDF |
| Morning | Research | Review hackathon rules, start benchmark research | Rules checklist |
| Afternoon | AI Engineer | Start Scanner Agent (PDF parser + signal detection) | Scanner MVP |
| Afternoon | Data Scientist | Build 7-signal detection algorithms | `signals.py` |
| Afternoon | Fullstack Dev | Build Upload Screen (Screen 1) | Working upload UI |
| Afternoon | Demo Lead | Share wireframes with Fullstack Dev for feedback | Approved wireframes |
| Afternoon | Research | Download Pakistan financial data sources | Research notes |

#### Day 2 — Saturday 17 May

| Time | Member | Task | Deliverable |
|------|--------|------|-------------|
| Morning | AI Engineer | Complete Scanner Agent + start Narrator Agent | Working scanner + narrator MVP |
| Morning | Data Scientist | Complete signal detection + urgency scoring + Demo Scenario 2 data | `urgency.py` + `demo_scenario_2.json` |
| Morning | Fullstack Dev | Complete Upload Screen + connect to backend API | End-to-end upload working |
| Morning | Research | Pakistan benchmark document | Benchmark reference doc |
| Afternoon | AI Engineer | Complete Narrator Agent + start Planner Agent | Working narrator |
| Afternoon | Data Scientist | Build PKR impact calculator + FBR tax calendar | Impact models complete |
| Afternoon | Fullstack Dev | Build Agent Trace Panel (Screen 2) | WebSocket trace working |
| Afternoon | Demo Lead | UX review with Fullstack Dev | Feedback documented |

#### Day 3 — Sunday 18 May

| Time | Member | Task | Deliverable |
|------|--------|------|-------------|
| Morning | AI Engineer | Complete Planner Agent + start Executor Agent | Working planner |
| Morning | Data Scientist | Build runway projection model (3 scenarios) | `runway.py` complete |
| Morning | Fullstack Dev | Build Risk Dashboard (Screen 3) + health score gauge | Dashboard rendering |
| Morning | Research | Write README first draft | `README.md` v1 |
| Afternoon | AI Engineer | Complete Executor Agent + agent handoff logic + trace logging | Full pipeline MVP |
| Afternoon | Data Scientist | Validate all calculations against demo data | Validation report |
| Afternoon | Fullstack Dev | Build Action Center (Screen 4) + mock simulation previews | Action cards + sim previews |
| Afternoon | Demo Lead | Review trace panel UX, provide feedback | UX feedback round 2 |

#### Day 4 — Monday 19 May

| Time | Member | Task | Deliverable |
|------|--------|------|-------------|
| Morning | AI Engineer | End-to-end pipeline test with Demo Scenario 1 | Pipeline passes all assertions |
| Morning | Data Scientist | Support AI Engineer with calculation debugging | Bug fixes |
| Morning | Fullstack Dev | Build Outcome Dashboard (Screen 5) + Recharts | Charts rendering correctly |
| Morning | Research | Document demo scenarios for submission | Demo docs |
| Afternoon | AI Engineer | Fix pipeline bugs, optimise for < 60 second completion | Sub-60s pipeline |
| Afternoon | Fullstack Dev | PWA configuration (manifest, service worker, icons) | Installable PWA |
| Afternoon | Fullstack Dev | Mobile responsive pass on all screens | All screens work at 375px |
| Afternoon | Research | Prepare submission checklist | Checklist ready |
| Afternoon | Demo Lead | Test full user flow end-to-end | Flow test report |

#### Day 5 — Tuesday 20 May — SUBMISSION DEADLINE (11:59 PM)

| Time | Member | Task | Deliverable |
|------|--------|------|-------------|
| Morning | AI Engineer | Generate Antigravity trace logs for submission | Trace JSON file |
| Morning | Fullstack Dev | Deploy: Vercel (frontend) + Railway (backend) | Production URLs |
| Morning | Fullstack Dev | Test PWA installation on Android Chrome + iOS Safari | Install verified |
| Morning | Research | Finalise README + submission docs | Final README |
| Afternoon | ALL | Integration testing on production deployment | All features working on prod |
| Evening | ALL | Submit qualifying round package | ✅ SUBMITTED |

**Qualifying round deliverables:**
- [ ] Production web URL (Vercel)
- [ ] Working PWA (installable)
- [ ] GitHub repository (public)
- [ ] README.md (complete)
- [ ] Agent trace logs (JSON)
- [ ] Demo Scenario 1 working end-to-end

### Week 2: POLISH & EXPAND (21–28 May)

| Days | Focus | Key Tasks |
|------|-------|-----------|
| 21–22 May | Demo Scenario 2 | Add bank statement parsing, test second demo, fix qualifying feedback |
| 23–24 May | PWA Polish | Service worker refinement, WhatsApp simulation UX, offline mode |
| 25–26 May | Performance | Edge cases, error handling, stress testing, < 45 second pipeline |
| 27–28 May | Pitch Prep | Pitch deck complete, pitch script written, rehearsals begin |

### Week 3: FINAL ROUND PREP (29 May – 5 June)

| Days | Focus | Key Tasks |
|------|-------|-----------|
| 29 May | Announcement | Confirm shortlisted for finals |
| 30–31 May | Demo Video | Record full 3–5 minute demo video |
| 1–2 June | Final Polish | Video editing, submission package, last bug fixes |
| 3–4 June | Rehearsal | 10+ pitch rehearsals, travel prep for Islamabad |
| **5 June** | **SUBMIT** | **Final round submission deadline** |

### Final Day — 7 June — ISLAMABAD PITCH

| Time | Activity |
|------|----------|
| 08:00 | Final rehearsal at venue |
| 09:00 | Equipment check (laptop, projector, backup phone hotspot) |
| TBD | 5-minute pitch + live demo + Q&A |

**Opening line:**
> "80% of Pakistani startups don't have a CFO. Zhenli is the CFO they can't afford — but can't afford not to have."

**Demo flow (live):**
1. Open Zhenli on laptop → show Upload screen
2. Drag ByteFlow P&L PDF → click Analyse
3. Show agent trace panel (judges love this) — pause to explain reasoning
4. Show risk dashboard — highlight 3 CRITICAL signals
5. Show action center — trigger simulations
6. Show WhatsApp preview on phone (PWA installed)
7. Show outcome dashboard — before/after runway chart
8. Close: "60 seconds. 3 risks found. 4 actions simulated. Runway extended 50%."

**Backup plan if live demo fails:**
- Pre-recorded demo video on USB drive
- Screenshots of each screen in pitch deck
- Backend running on local machine as fallback
