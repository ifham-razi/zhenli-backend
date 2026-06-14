# Clone FinSight Agent Architecture into Zhenli Backend

Adapt the **FinSight** multi-agent orchestration framework into **zhenli-backend** as the core AI agent orchestrator for the Zhenli platform.

## Confirmed Decisions

- **Name**: `zhenli` (not ledgermind)
- **API**: FastAPI with clean route architecture
- **Code Executor**: Yes — `AsyncCodeExecutor` included
- **Demo Data**: Yes — `demo_data/` with sample fixtures
- **Agent Domain**: Stubs now, real logic later
- **Frontend**: Separate `zhenli-app` (Next.js) — not part of this plan

## Directory Structure

```
zhenli-backend/
├── .env.example
├── .gitignore
├── pyproject.toml
├── requirements.txt
├── Readme.md
├── run_orchestrator.py
│
├── src/
│   ├── __init__.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base_agent.py
│   │   ├── ingestor/
│   │   │   ├── ingestor.py
│   │   │   └── prompts/prompts.yaml
│   │   ├── signal_scanner/
│   │   │   ├── signal_scanner.py
│   │   │   └── prompts/prompts.yaml
│   │   ├── narrative/
│   │   │   ├── narrative.py
│   │   │   └── prompts/prompts.yaml
│   │   ├── action_planner/
│   │   │   ├── action_planner.py
│   │   │   └── prompts/prompts.yaml
│   │   └── executor/
│   │       ├── executor.py
│   │       └── prompts/prompts.yaml
│   ├── config/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   └── default_config.yaml
│   ├── memory/
│   │   ├── __init__.py
│   │   ├── variable_memory.py
│   │   └── prompts/prompts.yaml
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   └── parsers/
│   │       ├── __init__.py
│   │       └── pdf_parser.py
│   └── utils/
│       ├── __init__.py
│       ├── llm.py
│       ├── code_executor_async.py
│       ├── async_bridge.py
│       ├── rate_limiter.py
│       ├── logger.py
│       ├── prompt_loader.py
│       └── helper.py
│
├── api/
│   ├── __init__.py
│   ├── main.py
│   ├── dependencies.py
│   └── routes/
│       ├── __init__.py
│       ├── health.py
│       ├── agents.py
│       └── tasks.py
│
├── runway_model/
│   └── __init__.py
├── pdf_generator/
│   └── __init__.py
├── antigravity/
│   └── implementation_plan.md
├── shared/
│   ├── __init__.py
│   └── constants.py
├── demo_data/
│   ├── .gitkeep
│   └── sample_pnl.json
└── tests/
    ├── __init__.py
    └── test_config.py
```

## Ported From Zhenli

| Component | Source | Changes |
|-----------|--------|---------|
| `BaseAgent` | `src/agents/base_agent.py` | Namespace only |
| `Config` | `src/config/config.py` | Namespace only |
| `Memory` | `src/memory/variable_memory.py` | Remove FinSight-specific types |
| `Tool` / `ToolResult` | `src/tools/base.py` | Direct port |
| Tool Registry | `src/tools/__init__.py` | Direct port |
| `AsyncLLM` / `LLM` | `src/utils/llm.py` | Direct port |
| `AsyncCodeExecutor` | `src/utils/code_executor_async.py` | Direct port |
| `AsyncBridge` | `src/utils/async_bridge.py` | Direct port |
| `RateLimiter` | `src/utils/rate_limiter.py` | Direct port |
| `Logger` | `src/utils/logger.py` | Rename finsight→zhenli |
| `PromptLoader` | `src/utils/prompt_loader.py` | Direct port |
