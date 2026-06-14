# Iteration 003 Walkthrough: Pipeline-First Refactor

This walkthrough covers the transition to a multi-source pipeline and the bug fixes that ensured 100% autonomous completion of the financial analysis chain.

## 1. API Architecture Shift
We replaced the individual task-creation endpoints with a unified **Pipelines API**. This simplifies the frontend integration and focuses on the end-to-end user value.

- **`POST /api/v1/pipelines/`**: Accepts a `sources` list. It triggers the `FinancialOrchestrator` in a background task.
- **`GET /api/v1/pipelines/<analysis_id>/traces`**: Aggregates reasoning steps from all agents in the pipeline into a single chronological view.
- **`GET /api/v1/pipelines/<analysis_id>/logs`**: Shows all tool results (parsing outputs, simulated actions) for the entire run.

## 2. Multi-Source Financial Ingestion
The `FinancialOrchestrator` now accepts multiple file paths. The `Ingestor` agent is prompted to process these sequentially or in parallel, allowing for multi-statement analysis (e.g., P&L + Balance Sheet + Bank Statements).

## 3. Resilience & Bug Fixes

### The "Zombie analysis_id" Fix
During testing, agents would fail after a checkpoint resume with a `NameError` or `KeyError` for `analysis_id`. We discovered that `BaseAgent.load()` was wiping out injected variables.
- **Solution**: Moved `_prepare_executor()` (which injects the ID) to occur *after* the state restoration in `async_run()`.

### The "Prompt Formatting" Fix
The `Executor` agent was crashing because its prompt template contained `{analysis_id}` but the variable wasn't passed to the string formatter.
- **Solution**: Updated `Executor._prepare_init_prompt` to explicitly inject `analysis_id`.

### Token Management (OpenRouter 402 Fix)
High default `max_tokens` (65k) were causing OpenRouter to block requests on low-credit accounts.
- **Solution**: Created `src/utils/constants.py` and hard-capped LLM requests at 8,192 tokens.

## 4. Verification
The pipeline was successfully tested with:
1. `FRSH_quarterly_income_statement.csv` (Financial Data)
2. `FRSH_vendor_agreement.txt` (Contractual Context)

The system now runs all 5 stages (Ingest -> Scan -> Narrative -> Plan -> Execute) autonomously without intervention.
