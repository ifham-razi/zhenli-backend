# Iteration 003: Multi-Source Pipeline & API Refactor

## Objective
Transition the Zhenli backend from a task-based individual agent approach to a consolidated, multi-source autonomous pipeline architecture. Ensure system resilience against external API limitations (OpenRouter) and state persistence bugs.

## Requirements
1. **API Refactor**:
   - Move from `/api/v1/tasks` to a dedicated `/api/v1/pipelines` endpoint.
   - Support multiple input sources (list of file paths) in a single pipeline trigger.
   - Implement consolidated monitoring endpoints for traces and logs.

2. **Core Orchestration**:
   - Update `FinancialOrchestrator` to handle multiple files in the Ingestor stage.
   - Ensure `analysis_id` propagation is robust across all 5 stages.

3. **System Resilience**:
   - Fix state restoration bugs where injected variables (`analysis_id`, `trace_logger`) were wiped during agent resume.
   - Implement centralized token management to prevent `402 Payment Required` errors on OpenRouter.

4. **Monitoring**:
   - Provide a way to view the "merged" reasoning traces of all agents in a single pipeline run.
