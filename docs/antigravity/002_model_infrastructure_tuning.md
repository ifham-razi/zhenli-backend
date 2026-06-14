# Iteration 002 — Model & Infrastructure Tuning

## Overview
This document summarizes the technical configuration changes made during the second iteration of the Zhenli backend development.

## 1. Model Migration (BYOK)
To ensure reliable execution and avoid OpenRouter credit limits, we migrated the entire agent pipeline to **Google Gemini 2.0 Flash**.

- **Models used**: `google/gemini-2.0-flash`
- **Provider**: OpenRouter (with BYOK enabled)
- **Rationale**: Faster inference, higher context window, and significantly lower cost/credit requirements for the hackathon MVP.

## 2. Token & Context Management
We encountered `402` (Insufficient Credits) errors when requesting large `max_tokens` on expensive models.
- **Action**: Set `max_tokens` to `8192` in `default_config.yaml`.
- **Result**: Complete reasoning traces are captured without early truncation, and the free-tier BYOK keys now handle the load.

## 3. Tool Registration & Discovery
We moved from manual tool registration to a dynamic category-based discovery system.
- **Ingestor**: Loads all `parsers`.
- **Narrative**: Loads all `narrator` tools.
- **ActionPlanner**: Loads all `planner` tools.
- **Executor**: Loads all `executor` tools.

## 4. Agent Trace Logging
The introduction of `TraceLogger` allows agents to record their internal state transitions in a way that is:
1. **Human-readable**: Visible in server logs.
2. **Machine-parseable**: Recorded in `Memory.log` for frontend consumption.
3. **Injected**: Automatically available in all agent `<execute>` blocks.

## Summary of Configuration State
| Variable | Value |
|----------|-------|
| `DS_MODEL_NAME` | `google/gemini-2.0-flash` |
| `VLM_MODEL_NAME` | `google/gemini-2.0-flash` |
| `MAX_TOKENS` | `8192` |
| `TRACE_LOGGING` | `ENABLED` |
