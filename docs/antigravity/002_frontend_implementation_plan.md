# Zhenli Frontend — Implementation Plan

## Current State
- **Next.js 14** scaffold is ready with App Router
- **Tailwind CSS 3.4+** configured with Zhenli design tokens (severity colors, brand, etc.)
- **shadcn/ui** components installed: Button, Card, Input, Badge, Textarea, Select, Dialog, Form, Tabs, Tooltip, Skeleton, Sonner
- **Dependencies** all installed: Framer Motion, Recharts, Zod, react-hook-form, lucide-react, next-pwa, next-themes
- **Utilities** ready: `api.ts` (fetch wrapper), `format.ts` (PKR formatting), `severity.ts` (color maps), `env.ts` (validated env vars), `cn()` helper
- **Root layout** with Inter font, ThemeProvider, TooltipProvider, Toaster

## Approach
Build screen-by-screen in pipeline order. Use **mock data** so screens render without the backend running — the API client is wired up and ready to swap in when backend is available.

---

## Phase 1: Foundation Layer

### 1.1 TypeScript Types — `src/types/api.ts`
Full API response types matching the backend Pydantic schemas:
- `ScanResponse`, `TraceResponse`, `AgentTrace`, `ReasoningStep`
- `RiskResponse`, `SignalNarrative`
- `ActionsResponse`, `Action`, `CombinedImpact`
- `ExecuteResponse`, `ExecutionLogEntry`
- `OutcomeResponse`, `Projections`

### 1.2 API Client Functions — `src/lib/api-client.ts`
Typed wrappers over the generic `api` helper:
- `scanDocument(file, companyName)` → `POST /api/scan`
- `getTrace(analysisId)` → `GET /api/trace`
- `getRisk(analysisId)` → `GET /api/risk`
- `getActions(analysisId)` → `GET /api/actions`
- `executeActions(analysisId)` → `POST /api/execute`
- `getOutcome(analysisId)` → `GET /api/outcome`

### 1.3 Mock Data — `src/lib/mock-data.ts`
Complete mock responses for ByteFlow Technologies Scenario 1 (3 CRITICAL signals, health score 28/100). This allows all screens to render without the backend.

### 1.4 Analysis Context — `src/lib/analysis-context.tsx`
React context to share `analysisId` + `useMockData` flag across the pipeline screens.

---

## Phase 2: Web Screens (5 screens)

### 2.1 Screen 1 — Upload (`/`)
**File:** `src/app/page.tsx`

Key features:
- Drag-and-drop zone with file validation (PDF, Excel, CSV, images ≤ 10MB)
- Text paste textarea alternative
- Company name input + PKR currency selector
- "Analyse Now" CTA with loading spinner
- On submit: call `/api/scan` → navigate to `/trace`
- All component IDs from PRD

### 2.2 Screen 2 — Agent Trace (`/trace`)
**File:** `src/app/trace/page.tsx`

Key features:
- 4 agent cards in vertical timeline with animated connector line
- Progress bar (0–100%)
- Real-time polling via `useTrace` hook (every 2s)
- Agent card state machine: Waiting → Active → Complete / Error
- Framer Motion spring animations on card transitions
- Auto-navigate to `/dashboard` on completion (2s delay)
- Export trace as JSON

### 2.3 Screen 3 — Risk Dashboard (`/dashboard`)
**File:** `src/app/dashboard/page.tsx`

Key features:
- Circular health score gauge (0–100, color-coded)
- Urgency badge (CRITICAL/HIGH/MEDIUM/LOW)
- Board summary card (3-sentence narrative)
- 7 signal cards in responsive 2-column grid
- Signal cards: detected/not-detected status, severity badge, expandable explanation
- "View Action Plan" CTA → `/actions`

### 2.4 Screen 4 — Action Center (`/actions`)
**File:** `src/app/actions/page.tsx`

Key features:
- 3 ranked action cards with PKR amounts, timeline badges, reasoning
- "Simulate All Actions" CTA
- After simulation: 4 artifact preview cards (2×2 grid)
  - WhatsApp green bubble preview
  - ERP journal entry table
  - Board PDF card with download
  - Email preview
- Navigate to `/outcome`

### 2.5 Screen 5 — Outcome Dashboard (`/outcome`)
**File:** `src/app/outcome/page.tsx`

Key features:
- Before/After comparison cards (red vs green)
- Runway projection area chart (Recharts) — current vs projected trajectory
- 3-scenario waterfall bar chart
- Execution log table
- Collapsible agent reasoning trace
- "Export Full Report" CTA

---

## Phase 3: Polish & PWA

### 3.1 Shared Components
- `<Navbar />` — top navigation with back button, Zhenli logo, breadcrumb
- `<HealthScoreGauge />` — reusable circular gauge (SVG)
- `<SeverityBadge />` — severity-colored badge
- `<TimelineBadge />` — Immediate/This Week/This Month

### 3.2 Mobile Bottom Navigation
- Home | Scan | Alerts tabs
- PWA standalone detection

### 3.3 Page Transitions
- Framer Motion `AnimatePresence` with `fadeIn` on route changes

---

## Execution Order
1. **Types + Mock data + Context** (foundation)
2. **Upload screen** (entry point)
3. **Trace screen** (pipeline visualization)
4. **Risk Dashboard** (signal cards, health gauge)
5. **Action Center** (action cards, simulation artifacts)
6. **Outcome Dashboard** (charts, comparison)
7. **Polish** (animations, navigation, mobile views)
