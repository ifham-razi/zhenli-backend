# ZHENLI PRD — Section 8: Automatic Ingestion — Continuous Monitoring

---

## 8. Automatic Ingestion — Continuous Monitoring

While the initial MVP focuses on manual document uploads, Zhenli's ultimate value proposition as an "always watching" AI CFO requires seamless, continuous monitoring. This section outlines the architecture and implementation plan for automatic ingestion.

### 8.1 Two Ingestion Modes

Zhenli supports two distinct modes for ingesting financial data:

**Mode 1: Manual Upload (Hackathon MVP)**
- **Mechanism:** User drag and drop triggers the pipeline immediately.
- **Trigger:** The upload action immediately initiates the 4-agent Antigravity pipeline.
- **Use Case:** Ad-hoc analysis, initial onboarding, and the primary flow for the hackathon qualifying round.

**Mode 2: Scheduled Auto-Ingestion (Design Now, Implement Post-MVP)**
- **Mechanism:** System automatically fetches data from connected third-party sources on a predefined schedule.
- **Sources Supported:**
  - QuickBooks Online API
  - Xero API
  - Bank statement email forwarding (`scan@zhenli.app`)
  - Google Drive folder polling (for accountant-uploaded reports)

### 8.2 Auto-Ingestion Trigger Flow

When Zhenli operates in continuous monitoring mode, the ingestion and analysis pipeline follows this specific flow:

1. **Scheduler Fires:** 
   - *Hackathon Architecture:* Supabase Edge Function
   - *Production Architecture:* Celery + Redis
2. **Data Fetching:** The Ingestion Agent fetches the latest document or data payload from the connected source.
3. **Delta Comparison:** The agent compares the new data against the last scan — it only runs the full pipeline if the data has meaningfully changed.
4. **Conditional Alerting:** 
   - **CRITICAL or HIGH Detected:** The Execution Agent immediately dispatches a WhatsApp alert to the founder, pushing them to view the dashboard and take action.
   - **No Change or LOW Detected:** The system performs a silent log update only, avoiding unnecessary alert fatigue for the user.

### 8.3 Hackathon Implementation Plan

To balance immediate delivery with the long-term vision, the implementation of auto-ingestion is staggered:

- **May 20 (Qualifying Round):** 
  - Implementation is restricted to **manual upload only**. The pipeline must work flawlessly for drag-and-drop scenarios.
- **June 5 (Final Round):** 
  - Implement a **simulated auto-ingestion** feature. The UI will feature a "Scheduled Scan" button that mocks the scheduled trigger flow without requiring live integrations.
- **Documentation & Demo:** 
  - The full auto-ingestion architecture (including CRON, delta comparison, and silent logging) must be described comprehensively in the project `README.md`.
  - The final demo video must verbally and visually explain how continuous monitoring operates.

### 8.4 UI Differences (Manual vs. Auto-Scan)

The frontend experience adapts based on how the data was ingested:

- **Auto-Scan Mode:**
  - The dashboard displays a distinct auto-scan badge: *"Last auto-scanned: 2 hours ago"*.
  - Prominent visual indicators show that Zhenli is actively monitoring the connected accounts in the background.
- **Manual Scan Mode:**
  - Follows the standard upload screen flow.
  - The user manually initiates the analysis and explicitly waits for the results.

---

## 9. Security Requirements

Zhenli handles highly sensitive financial data, requiring enterprise-grade security from day one. This section outlines the 5-layer security architecture, regulatory compliance, and demo-specific safeguards.

### 9.1 The 5 Security Layers

#### Layer 1 — Data in Transit
- **Encryption:** HTTPS enforced everywhere with a minimum of TLS 1.2.
- **CORS Policy:** Restricted to the exact frontend domain only. Wildcard (`*`) is strictly prohibited.
- **Security Headers:** Enforce `X-Content-Type-Options`, `X-Frame-Options`, and `Strict-Transport-Security` (HSTS) on all backend responses.

#### Layer 2 — Data at Rest
- **Zero-Retention Model:** Uploaded files are deleted immediately from the filesystem/memory after parsing is complete.
- **Error Handling:** Use `try/finally` blocks to guarantee file deletion, even if the parser throws an error.
- **Log Sanitisation:** Agent trace logs must contain summaries only. Raw PKR figures are never persisted in logs.
- **Database Security:** Row Level Security (RLS) is enabled and enforced on ALL Supabase tables.
- **Version Control:** Local `/logs/` directories must be strictly excluded via `.gitignore`.

#### Layer 3 — Session Isolation
- **Identifiers:** Use cryptographically unguessable UUID v4 for the `analysis_id`.
- **Scoping:** All generated data (traces, artifacts, projections) must be scoped exclusively under its parent `analysis_id`.
- **Ephemeral Storage:** The `analysis_id` and associated Supabase records expire and are auto-deleted after 24 hours.

#### Layer 4 — Secrets Management
- **Environment Isolation:** All keys must be stored in environment variables. Hardcoding is strictly forbidden.
- **Git Ignore:** Ensure `.env` and `.env.local` are explicitly in `.gitignore`.
- **Separation of Environments:** Maintain completely separate keys for development and production environments.
- **Key Rotation:** All API and database keys must be forcefully rotated immediately after the June 7th demo.
- **Supabase Keys:** The Supabase `anon` key is permitted on the frontend. The `service_role` key must exist ONLY on the backend.

#### Layer 5 — Input Validation
- **File Validation:** Validate uploaded file types by reading their "magic bytes," not just checking the `.ext` extension.
- **Payload Validation:** Enforce strict Pydantic v2 schemas on all incoming request bodies.
- **Path Traversal Protection:** Sanitize all file names and strip malicious paths.
- **Execution Safety:** The use of `eval()` or `exec()` in the codebase is strictly prohibited.

### 9.2 Pakistani Regulatory Context

Zhenli is designed with an awareness of local Pakistani compliance frameworks:
- **SECP Confidentiality:** System architecture prevents unauthorized sharing of corporate financial states, maintaining SECP fiduciary confidentiality norms.
- **SBP Audit Trails:** The State Bank of Pakistan's requirement for traceable automated financial decision-making is satisfied entirely by Zhenli's robust `agent_trace.json` logs.
- **Data Residency Roadmap:** Hosted via Vercel/Railway for the hackathon MVP, with a committed post-hackathon migration to UAE region servers to better align with local data sovereignty expectations.

### 9.3 Security for Demo Day (June 7th)

To guarantee a flawless and secure presentation:
- **Mock Data Only:** The demo will exclusively use synthetic demo data (ByteFlow & Zara Textiles). **NO real company financials** will be uploaded during the live presentation.
- **API Simulation:** Ensure `TWILIO_ACCOUNT_SID=mock` is set so no real SMS messages are accidentally broadcasted.
- **Database Isolation:** Use a completely separate, dedicated "Demo" Supabase instance for the live pitch.
- **Post-Demo Routine:** Rotate all environment keys and database passwords immediately after stepping off the stage.

### 9.4 Data Flow & Lifecycle Diagram

```text
[User Upload]
      │
      ▼
[Memory/Temp File] ──(Validation: Magic Bytes, Size limit)
      │
      ▼
[Financial Scanner] ──(Parses data into structured JSON)
      │
      ├─► [Temp File DELETED immediately via try/finally]
      │
      ▼
[Agent Pipeline (Narrator, Planner, Executor)] ──(Uses JSON only)
      │
      ▼
[Supabase / Traces] ──(Stored under unguessable UUID v4)
      │
      ▼
[24-Hour Expiry] ──(Database auto-deletes trace and artifacts)
```

### 9.5 Threat Model

| Threat | Likelihood | Impact | Mitigation |
|--------|------------|--------|------------|
| **Malicious File Upload** (e.g., shell script disguised as PDF) | Medium | High | Magic byte validation; No execution context; Files deleted post-parsing. |
| **Cross-Tenant Data Leak** | Low | Critical | UUID v4 identifiers; Supabase RLS enforced; 24-hour TTL auto-deletion. |
| **API Key Exposure** in frontend repo | Medium | High | Strict `.gitignore`; `service_role` key restricted to backend only. |
| **Prompt Injection** (manipulating financial text to break agents) | Low | Medium | Strict Pydantic v2 schemas force the LLM output into expected data types. |

### 9.6 Pre-Deployment Security Checklist

- [ ] `.env` and `.env.local` absent from git history
- [ ] Supabase RLS enabled on all tables
- [ ] `TWILIO_ACCOUNT_SID=mock` verified in production environment
- [ ] CORS explicitly set to `https://zhenli.vercel.app` (no `*`)
- [ ] File deletion `finally` block verified in `scanner.py`
- [ ] Demo Supabase instance completely isolated from dev instance

### 9.7 Judge-Ready Pitch Answer

**Q: How do you handle sensitive financial data securely?**

> "Zhenli operates on a strict zero-retention model. The moment a document is parsed, the file is permanently deleted from our servers, leaving only an anonymised, 24-hour encrypted session in the database. Furthermore, every action the AI takes is cryptographically logged in an SBP-compliant audit trail, ensuring complete transparency without compromising data residency."

---

## 10. Historical Data & Continuous Monitoring Intelligence

**Core Principle: DELETE THE DOCUMENT. KEEP THE INTELLIGENCE.**

Zhenli resolves the tension between zero-retention security and continuous monitoring intelligence by never storing the raw files or raw PKR figures. Only derived intelligence—such as signal severity labels and health metrics—is persisted.

### 10.1 Data Retention Scope

**Deleted Immediately (Zero Retention):**
- Original PDF/CSV/Excel/image file
- Raw extracted financial figures
- Any intermediate parser output containing raw numbers

**Kept in `scan_history` Table (Per Scan / Per Company):**
- `health_score`: (0-100 integer)
- `overall_urgency`: (CRITICAL / HIGH / MEDIUM / LOW)
- `runway_months`: (decimal, e.g., 3.2)
- 7 signal severity labels: (CRITICAL / HIGH / MEDIUM / LOW / NONE)
- Action titles only: (no PKR amounts)
- Action outcomes: (approved / deferred / dismissed)
- Scan timestamp and period label: (e.g., "Oct 2025")

### 10.2 Supabase `scan_history` Schema

```sql
CREATE TABLE scan_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID NOT NULL,
    scan_timestamp TIMESTAMPTZ DEFAULT NOW(),
    period_label TEXT NOT NULL,
    ingestion_mode TEXT CHECK (ingestion_mode IN ('manual', 'scheduled')),
    health_score INTEGER CHECK (health_score BETWEEN 0 AND 100),
    overall_urgency TEXT CHECK (overall_urgency IN ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW')),
    runway_months DECIMAL(5,2),
    signal_burn_rate TEXT,
    signal_margin_compression TEXT,
    signal_revenue_concentration TEXT,
    signal_expense_spike TEXT,
    signal_runway_shortfall TEXT,
    signal_ar_aging TEXT,
    signal_fbr_tax_risk TEXT,
    action_1_title TEXT,
    action_1_outcome TEXT,
    action_2_title TEXT,
    action_2_outcome TEXT,
    action_3_title TEXT,
    action_3_outcome TEXT
);

-- Row Level Security (RLS) Policy
ALTER TABLE scan_history ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Companies can only view their own scan history" 
ON scan_history 
FOR SELECT 
USING (auth.uid() = company_id);
```

### 10.3 Function: `get_company_context()`

This core function fetches the last 6 scans for `company_id`.
**Returns:**
- `scan_count`: Total scans on record.
- `health_trend`: Array of recent health scores.
- `runway_trend`: Array of recent runway month values.
- `consecutive_critical`: Integer count of consecutive CRITICAL urgency statuses.
- `seasonal_baseline`: Detection of seasonal dips.
- `approved_actions`: List of past actions the user approved.
- `action_effectiveness`: Assessment of whether approved actions improved the next scan.

*Note: The Action Planner Agent MUST call this function before generating recommendations.*

### 10.4 How History Improves Agent Intelligence

- **Scanner Agent:** Establishes a company-specific baseline rather than relying strictly on generic thresholds.
- **Narrator Agent:** Provides contextual narratives (e.g., "This is your 3rd consecutive CRITICAL month" rather than just "CRITICAL").
- **Planner Agent:** Prioritises previously approved action types, detects seasonality, and avoids repeating dismissed suggestions.
- **All Agents:** Inherit trend direction context (Worsening / Stable / Improving) to calibrate response tone.

### 10.5 New Outcome Dashboard Components

- **Health Score Trend Chart:** Recharts line chart plotting the last 6 scans.
- **Signal History Heatmap:** A 7 (signals) × 6 (months) grid with colour-coded severity cells.
- **Action Effectiveness Tracker:** Visualizes recommended vs. approved actions against next-scan impact.
- **Consecutive Alert Counter Badge:** e.g., "3rd Alert".
- **Trend Direction Badge:** WORSENING / STABLE / IMPROVING.

### 10.6 Hackathon Implementation Plan

- **May 20 (Qualifying Round):** Store a `scan_history` row after every analysis and display the total scan count on the dashboard.
- **June 5 (Final Round):** Pre-seed 3 months of history for ByteFlow in Supabase:
  - **August 2025:** `health_score`=52, `urgency`=HIGH, `runway_months`=5.1
  - **September 2025:** `health_score`=38, `urgency`=HIGH, `runway_months`=4.2
  - **October 2025:** `health_score`=28, `urgency`=CRITICAL, `runway_months`=3.2
  - **Demo Script:** When the October P&L is uploaded on stage, the Action Planner Agent will state: *"This is your 3rd consecutive month of declining health. Runway has shortened 1.9 months in 2 months — escalating to CRITICAL response mode."*
  - **Visuals:** Show the visually alarming 52→38→28 health score trend chart to judges.

### 10.7 User Consent Notice

(Displayed before the first document upload)
> "We delete your document immediately after analysis. We store only financial health scores and signal summaries to track your progress over time. No raw financial figures are ever saved."

### 10.8 Judge-Ready Pitch Answer

**Q: How do you balance continuous historical tracking with data privacy?**

> "We follow a delete-the-document, keep-the-intelligence principle. Your P&L file is gone within seconds. What we retain is your financial health score — the same way a doctor keeps your blood pressure reading, not your blood sample. This history lets Zhenli say 'this is your third consecutive critical month' instead of just reacting to today."
