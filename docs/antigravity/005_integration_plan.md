# Zhenli Frontend-Backend Integration Plan

This document outlines the complete plan to refactor and integrate the frontend and backend pipeline based on the architecture PRD.

## 1. Backend: File Upload & Pipeline API Refactoring

Currently, the backend triggers the pipeline using local file paths. We need to update this to accept file uploads over the API.

**Changes required:**
1. **Update `pipelines.py` (or create `analyze.py`)**:
   - Create a `POST /api/v1/analyze` endpoint that accepts `multipart/form-data` with `file`, `company_name`, and `currency`.
   - Save the uploaded file temporarily to the backend filesystem (or Supabase Storage) so the Ingestor agent can read it.
   - Generate a unique `analysis_id`.
   - Start the pipeline asynchronously in a background task, passing the `analysis_id` to the orchestrator.
   - Return `{ "analysis_id": <id>, "status": "processing" }`.

2. **Implement Trace & Result Endpoints**:
   - `GET /api/v1/analyze/{analysis_id}/trace`: Poll for real-time agent trace logs.
   - `GET /api/v1/analyze/{analysis_id}/result`: Retrieve final generated artifacts (SignalReport, RiskNarrative, ActionPlan).
   - Alternatively, implement the WebSocket trace route `WS /api/v1/analyze/{analysis_id}/trace`.

## 2. Backend: Supabase Integration & Agent Reasoning Logs

The pipeline output and intermediate reasoning steps must be persisted to Supabase tables, removing the reliance on local file state and mock DBs.

**Changes required:**
1. **Supabase Client Setup**:
   - Ensure the Supabase client (`supabase-py`) is initialized with `SUPABASE_URL` and `SUPABASE_KEY` inside `core/config.py`.
2. **Logging to Supabase**:
   - Update `FinancialOrchestrator` and `Memory` (or `trace_logger.py`) to save each agent's reasoning step directly into an `agent_traces` Supabase table linked by `analysis_id`.
3. **Saving Final Outcomes**:
   - Once the Execution Agent finishes, save the final aggregated results (signals, narrative, actions) to an `analysis_results` table in Supabase.

## 3. Frontend: Upload Component Refactoring

The frontend currently uses mock data and old API contracts.

**Changes required:**
1. **Update `upload/page.tsx`**:
   - Remove the `useMockData` logic.
   - Call the updated `scanDocument` from `api-client.ts`, passing the `File`, `companyName`, and `currency`.
   - Navigate to `/trace/{analysis_id}` using the ID returned from the backend.
2. **Update `api-client.ts`**:
   - Ensure `scanDocument` uses `multipart/form-data` and points to `/api/v1/analyze` (or whatever path the backend proxy uses).
   - Update trace polling and result fetching to use the correct v1 endpoint structure.

## 4. Frontend: Trace Panel & Dashboard Data Hydration

1. **Agent Trace View (`/trace/[id]/page.tsx`)**:
   - Refactor trace polling to fetch from `GET /api/v1/analyze/{id}/trace` (or connect via WebSocket).
   - Dynamically render the "running agents in proper flow with reasoning".
2. **Dashboard Views (`/risk`, `/actions`, `/outcome`)**:
   - Fetch the final data using the new API endpoints.
   - Parse and display the data as specified in the PRD, relying on Supabase-backed data rather than local mocks.
