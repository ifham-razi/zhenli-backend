# Zhenli Backend — Build Tasks (Iteration 001)

- [x] Project scaffolding (.gitignore, pyproject.toml, requirements.txt, .env.example, Readme.md)
- [x] Utils layer (llm, logger, code_executor, async_bridge, rate_limiter, prompt_loader, helper)
- [x] Config layer (config.py, default_config.yaml)
- [x] Tools layer (base.py, registry __init__, parsers/pdf_parser)
- [x] Memory layer (variable_memory.py, prompts)
- [x] Agent framework (base_agent.py)
- [x] Domain agents (ingestor, signal_scanner, narrative, action_planner, executor)
- [x] API layer (FastAPI main, routes: health, agents, tasks)
- [x] API Integration (Connect task management to agent lifecycle)
- [x] Environment Setup (Load .env via python-dotenv)
- [x] Model Configuration (Initial OpenRouter/Gemini setup)
- [x] Entry point (run_orchestrator.py)
- [x] Scaffold dirs (runway_model, pdf_generator, antigravity, shared, demo_data)
- [x] Tests (test_config.py) — 8/8 passing
- [x] Verification — all imports + FastAPI routes confirmed
