# Iteration 001 — Clone FinSight Agent Architecture

## Summary

Ported the entire FinSight multi-agent orchestration framework into `zhenli-backend`. The repo is now a fully functional Python agent orchestrator with FastAPI REST endpoints, ready for domain-specific logic.

## What Was Built

### Core Framework (ported from FinSight)
| Component | File | Status |
|-----------|------|--------|
| **BaseAgent** | `src/agents/base_agent.py` | ✅ Full port — registry, checkpointing, LLM loop, tool dispatch |
| **Memory** | `src/memory/variable_memory.py` | ✅ Simplified — removed FinSight-specific types |
| **Config** | `src/config/config.py` | ✅ Full port — YAML + `${ENV_VAR}` interpolation |
| **AsyncLLM / LLM** | `src/utils/llm.py` | ✅ Full port — OpenAI-compatible with retries |
| **AsyncCodeExecutor** | `src/utils/code_executor_async.py` | ✅ Full port — sandboxed Python execution |
| **AsyncBridge** | `src/utils/async_bridge.py` | ✅ Full port — sync→async for tool calls |
| **RateLimiter** | `src/utils/rate_limiter.py` | ✅ Full port — token-bucket per service |
| **Logger** | `src/utils/logger.py` | ✅ Ported — renamed to `zhenli`, contextvars |
| **PromptLoader** | `src/utils/prompt_loader.py` | ✅ Full port — YAML prompt templates |
| **Tool Registry** | `src/tools/__init__.py` | ✅ Full port — auto-discovery + registration |

### Domain Agents (stubs with prompt templates)
| Agent | File | Prompt |
|-------|------|--------|
| Ingestor | `src/agents/ingestor/ingestor.py` | `prompts/prompts.yaml` |
| Signal Scanner | `src/agents/signal_scanner/signal_scanner.py` | `prompts/prompts.yaml` |
| Narrative | `src/agents/narrative/narrative.py` | `prompts/prompts.yaml` |
| Action Planner | `src/agents/action_planner/action_planner.py` | `prompts/prompts.yaml` |
| Executor | `src/agents/executor/executor.py` | `prompts/prompts.yaml` |

### API Layer (FastAPI)
| Route | Method | Description |
|-------|--------|-------------|
| `/health` | GET | Health check |
| `/` | GET | API info |
| `/api/v1/agents/` | GET | List all registered agents |
| `/api/v1/agents/{name}` | GET | Agent details |
| `/api/v1/tasks/` | GET | List tasks |
| `/api/v1/tasks/` | POST | Create task |

### Scaffold Directories
- `runway_model/` — cash flow scenarios (empty)
- `pdf_generator/` — board PDF export (empty)
- `antigravity/` — workflow config & plans
- `shared/` — constants & types
- `demo_data/` — sample P&L fixture included

## Verification

- **8/8 tests passing** — tool registry, agent registry, logger, rate limiter, async bridge, constants, demo data
- **FastAPI app** — all 6 custom routes confirmed
- **Editable install** — `pip install -e ".[dev]"` succeeds clean
