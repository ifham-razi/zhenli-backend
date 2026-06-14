# Iteration 004: Pipeline Stabilization & Agent Validation

## Objective
To achieve a stable, deterministic, and resilient multi-agent financial pipeline by enforcing strict structural integrity, input sanitization, and output validation across all 5 stages of the Zhenli architecture.

## Requirements
1. **Output Validation & Schema Enforcement**:
   - Intercept LLM output across all 5 agents (Ingestor, SignalScanner, Narrative, ActionPlanner, Executor) using `_handle_final_action`.
   - Prevent JSON parsing crashes downstream by ensuring defaults and bounding numerical values (e.g., clamping health scores to 0-100).
   - Ensure required schemas (like exactly 7 signals in the SignalReport) are always met, adding safe fallbacks (e.g., `INSUFFICIENT_DATA`) when data is missing.
   
2. **Global Variable & Environment Guards**:
   - Prevent the LLM from executing malicious or destructive Python code during execution blocks.
   - Filter out `trace_logger` redefinitions (e.g., `class TraceLogger`) across all agents' `_handle_code_action` hooks.
   - Inject environment variables correctly and manage `.env` configs for seamless restarts.

3. **Performance Optimization & Latency**:
   - Cap excessive LLM generation loops (e.g., reduce `max_iterations` to 3 for Narrative and SignalScanner).
   - Implement "Demo Data Caching" in the Ingestor to bypass expensive LLM processing for known demo datasets (e.g., Freshworks), reducing ingestion time from >20s to <1s.

4. **Action Planner Logic Separation**:
   - Enforce a strict separation between real financial interventions (e.g., "Audit discretionary spend") and document upload requests (e.g., "Upload balance sheet").
   - Update YAML prompts to cleanly pass through Python's string formatter using double curly braces `{{ }}`.
