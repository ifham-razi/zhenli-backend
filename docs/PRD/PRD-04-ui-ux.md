# ZHENLI PRD — Section 8 & 9: UI/UX Specifications

> **Version:** 3.0 | **Updated:** 17 May 2026  
> **Focus:** Major UX flows, screen purposes, navigation architecture

---

## Design System (Tokens Only)

| Token | Value |
|-------|-------|
| Brand | `#185FA5` (Zhenli Blue) |
| Danger | `#EF4444` (Red) |
| Warning | `#F59E0B` (Amber) |
| Success | `#10B981` (Emerald) |
| Info | `#3B82F6` (Blue) |
| Dark BG | `#0F172A` (Navy) |
| Font | Inter (Google Fonts) |
| Currency | PKR — `formatPKR(amount)` on all money values |

**Severity → Colour:** CRITICAL=Red · HIGH=Amber · MEDIUM=Blue · LOW=Emerald · NONE=Grey

---

## Route Architecture

```
(marketing)/          PUBLIC — no auth, no sidebar
  /                   Landing page
  /pricing            Pricing (post-hackathon)

(auth)/               PUBLIC — no sidebar, centred card
  /login
  /signup
  /forgot-password
  /reset-password
  /verify-email

(app)/                PROTECTED — requires Supabase session → redirect /login
  /                   Upload screen (home)
  /setup              First-run onboarding (no company profile yet)
  /trace/[id]         Agent trace panel
  /dashboard/[id]     Risk dashboard
  /actions/[id]       Action center
  /outcome/[id]       Outcome dashboard
  /account            User profile + plan
  /settings/company   Company profile
  /settings/actions   Agent permissions
  /settings/integrations  Data sources
  /settings/billing   Subscription (placeholder)
```

---

## Navigation Flow (Happy Path)

```
Landing → Signup → Verify Email → Setup (onboarding) → Upload
  → Trace → Dashboard → Actions → Outcome
```

**Returning user:** Landing → Login → Upload (skips setup)

**Back navigation:** Available on all analysis screens to return to the previous step.

---

## Auth State Machine

```
Unauthenticated → /login or /signup
  ↓ Google OAuth or email+password
Authenticated, no company → /setup
  ↓ completes onboarding
Authenticated, has company → / (Upload)
  ↓ analysis pipeline
/trace/[id] → /dashboard/[id] → /actions/[id] → /outcome/[id]
```

---

## Section 9 — SaaS Screens

### Landing Page `/` (marketing)

**Purpose:** Explain Zhenli, drive signups.

**Sections:**
1. **Hero** — Headline + tagline + "Start Free" CTA → `/signup`
2. **How It Works** — 3 steps: Upload → AI detects 7 signals → Actions in 60s
3. **Signal Preview** — 3 decorative signal cards (Burn Rate, Runway, Margin)
4. **Demo Numbers** — ByteFlow: 3.2mo → 4.8mo runway in 60 seconds
5. **Footer CTA** → `/signup`

---

### Sign Up `/signup`

- Full name · Email · Password (show/hide)
- **"Create Account"** CTA
- **"Continue with Google"** (Supabase OAuth)
- Link to `/login`
- On submit → Supabase `signUp()` → redirect to `/verify-email`

---

### Log In `/login`

- Email · Password · Forgot password link → `/forgot-password`
- **"Sign In"** CTA
- **"Continue with Google"**
- Link to `/signup`
- On submit → Supabase `signInWithPassword()` → redirect to `/` or `/setup`

---

### Forgot Password `/forgot-password`

- Email field → "Send Reset Link"
- Supabase `resetPasswordForEmail()` → confirmation message

---

### Reset Password `/reset-password`

- New password + confirm → "Set New Password"
- Supabase `updateUser()` → redirect to `/login`

---

### Email Verification `/verify-email`

- State A: "Check your inbox" + Resend button
- State B: Verified → auto-redirect to `/setup`

---

### First-Run Setup `/setup`

**Trigger:** Authenticated user with no row in `companies` table.  
**3-step form:**

| Step | Fields |
|------|--------|
| 1 — Company | Name (required), Industry (dropdown), City (dropdown), Currency: PKR (fixed) |
| 2 — Notifications | WhatsApp number (optional), alert toggles |
| 3 — Done | Confirmation + "Upload Your First Document" → `/` |

---

## Section 8 — Analysis Screens

### Screen 1 — Upload `/`

**Purpose:** Accept financial document + trigger pipeline.

**Key elements:**
- Drag-and-drop zone (accepts PDF, Excel, CSV, image)
- OR — Manual text paste area
- Company name field (auto-filled from company profile)
- **"Analyse Now"** CTA → `POST /api/v1/analyze` → redirect to `/trace/{id}`
- Upload progress indicator
- File validation: type + 10MB limit with error toast
- Consent note: "Document deleted immediately after analysis."

---

### Screen 2 — Agent Trace `/trace/[id]`

**Purpose:** Show the 4-agent pipeline running in real-time.

**Key elements:**
- Overall progress bar (0% → 100%)
- 4 agent cards in vertical timeline (Scanner → Narrator → Planner → Executor)
- Each card: status (Waiting / Active / Complete / Error), streaming reasoning steps
- Export trace as JSON button
- On pipeline complete → auto-navigate to `/dashboard/{id}` after 2s delay

**Data:** WebSocket `wss://api/analyze/{id}/trace` (fallback: poll every 2s)

---

### Screen 3 — Risk Dashboard `/dashboard/[id]`

**Purpose:** Financial health assessment — score, signals, narrative.

**Key elements:**
- Health Score gauge (0–100, colour-coded by severity range)
- Overall urgency badge (CRITICAL / HIGH / MEDIUM / LOW)
- Total monthly PKR at risk (prominent)
- Board summary card — 3-sentence plain-language narrative
- Historical context badge — "3rd consecutive CRITICAL" (if scan history exists)
- 7 signal cards in 2-column grid — each shows: severity dot, name, detected/not, one-line detail, expand for full explanation
- **"View Action Plan"** CTA → `/actions/{id}`

---

### Screen 4 — Action Center `/actions/[id]`

**Purpose:** Show 3 ranked corrective actions + simulate 4 execution actions.

**Key elements:**
- Combined impact bar: Monthly Savings · Runway Extension · % Improvement
- 3 ranked action cards — rank badge, title, PKR amount, timeline badge (Immediate / This Week / This Month), runway impact, collapsible reasoning
- **"Simulate All Actions"** CTA → triggers 4 simulations
- 4 artifact cards (appear post-simulation):
  1. WhatsApp alert preview (green bubble)
  2. ERP journal entry (debit/credit table)
  3. Board PDF brief (download button — real file)
  4. Vendor email draft (To / Subject / Body)
- Navigate to Outcome after simulation

---

### Screen 5 — Outcome Dashboard `/outcome/[id]`

**Purpose:** Before/after comparison, projections, audit log.

**Key elements:**
- Before (red) vs After (emerald) metric cards — runway months + monthly burn
- Runway area chart — current trajectory vs post-action trajectory (6 months)
- Scenario bar chart — Conservative / Base / Optimistic (uses Recharts `Cell` per bar)
- Historical charts (finals): health score trend line, 7×6 signal heatmap
- Execution audit log table — Timestamp · Simulation · Status · Details
- Agent reasoning trace (collapsible)
- Next review date (+30 days)
- **"Export Full Report"** button (generates PDF)

---

## Account & Settings

### Account Page `/account`

- Profile: name (editable), email (read-only), avatar
- Company: summary view → link to `/settings/company`
- Security: change password, connected OAuth accounts, Sign Out
- Plan: "Free — Hackathon Demo" badge, usage count, View Plans link

---

### Settings — Company `/settings/company`

- Company name, industry, city, currency (PKR, fixed), WhatsApp number
- Save Changes · Delete Account (destructive, modal confirm)

---

### Settings — Agent Actions `/settings/actions`

- 4 permission toggles: WhatsApp Alerts · Vendor Emails · ERP Journal Entries · Board PDF

---

### Settings — Integrations `/settings/integrations`

| Source | Status |
|--------|--------|
| QuickBooks Online | Coming Soon |
| Xero | Coming Soon |
| Email forwarding (`scan@zhenli.app`) | Active — copy address |
| Google Drive | Coming Soon |
| Scheduled Scan | Toggle (finals demo) |

---

### Settings — Billing `/settings/billing`

- Current plan: "Free — Hackathon Demo"
- Feature table (Free / Pro / Enterprise) — all upgrade CTAs disabled with "Coming Soon"

---

## Sidebar Structure

```
[Logo]
+ New Analysis

── Recent Analyses ──
  [Analysis history items]

── Settings ──
  Data Sources
  Agent Actions

── Footer ──
  [Avatar] Name / Company → /account
  [Settings icon] → /settings/company
```

---

## Mobile PWA Screens

### Mobile Home

- Health score circle (large, centred)
- Last scan timestamp + mode badge (Manual / Auto-scan)
- Quick stats: Runway · Burn Rate · Health
- "Upload New Document" full-width CTA
- Bottom nav: Home · Scan · Alerts

### Mobile Risk Alert

- Red/amber gradient header by severity
- 3-bullet risk summary (large text)
- WhatsApp message preview
- "View Full Analysis" CTA → `/dashboard/{id}`

### Mobile Action Approval

- Top action card (60% screen height): title, PKR amount, timeline, runway impact
- Approve (full width, emerald) · Defer (half, amber) · Dismiss (half, grey)
- Swipe right = Approve, Swipe left = Dismiss
- Remaining actions (#2, #3) as compact cards below

---

## PWA Requirements

- `manifest.webmanifest` — name, icons, theme `#185FA5`, `display: standalone`
- Icons: `icon-192.png` + `icon-512.png` in `public/icons/`
- Service worker (next-pwa, disabled in dev)
- Apple touch icon + `apple-mobile-web-app-capable` meta tags
- Offline fallback page

---

## Database (Auth Layer)

```sql
-- Supabase Auth handles users (auth.users)

CREATE TABLE companies (
  id         UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id    UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  name       TEXT NOT NULL,
  industry   TEXT,
  city       TEXT,
  currency   TEXT DEFAULT 'PKR',
  whatsapp_number TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
-- RLS: users see only their own row
```

---

## Key UX Decisions

| Decision | Why |
|----------|-----|
| Google OAuth as primary signup | Lower friction for tech founders |
| Email verification required | Links scan history to verified account |
| Setup is separate from upload | Company name stored once, not per-upload |
| No multi-company support | Out of scope for hackathon |
| Sidebar hidden on auth/marketing screens | Standard SaaS pattern |
| PKR fixed at account level | Not per-analysis — always PKR |
| Analysis screens require auth | Scan history tied to user account |

---

## Open Gaps — Priority Order

| # | Gap | Priority |
|---|-----|----------|
| 1 | PWA icons (`icon-192.png`, `icon-512.png`) missing | 🔴 Critical |
| 2 | Auth flow not implemented (all `(app)` routes are open) | 🔴 Critical |
| 3 | `companies` table + Supabase session guard | 🔴 Critical |
| 4 | `/settings/integrations` is a 404 | 🔴 Critical |
| 5 | `#btn-download-pdf` has no handler | 🔴 Critical |
| 6 | Scenario bar chart missing `Cell` per bar (wrong colours) | 🔴 Critical |
| 7 | Landing page (marketing) | 🟡 High |
| 8 | Login / Signup / Forgot Password screens | 🟡 High |
| 9 | Account page (`/account`) | 🟡 High |
| 10 | Mobile PWA screens (Home, Alert, Approval) | 🟡 High |
| 11 | `#btn-export-report` handler (PDF generation) | 🟡 High |
| 12 | Route groups — remove sidebar from upload/setup | 🔵 Medium |
| 13 | Historical charts (health trend, signal heatmap) | 🔵 Medium (Finals) |
| 14 | Scheduled Scan button in integrations | 🔵 Medium (Finals) |
