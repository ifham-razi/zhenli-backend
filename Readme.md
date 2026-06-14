# Zhenli Backend

**Multi-agent AI orchestrator for financial operations and CFO intelligence.**

Zhenli Backend is the core AI agent orchestration engine that powers the Zhenli platform. It provides a modular, extensible framework for building and running AI agents that collaborate to ingest financial data, detect signals, generate narratives, plan actions, and execute workflows.

## Architecture

```
src/
├── agents/          ← Agent framework + domain agents
├── config/          ← YAML-driven configuration with env var interpolation
├── memory/          ← Shared memory & agent lifecycle management
├── tools/           ← Tool registry with auto-discovery
└── utils/           ← LLM wrappers, code executor, logging, etc.

api/                 ← FastAPI REST endpoints
runway_model/        ← Deterministic cash flow scenarios
pdf_generator/       ← Board-ready PDF export
antigravity/         ← Workflow config & agent task graphs
shared/              ← Types, constants, playbooks
demo_data/           ← Sample P&L fixtures for development
```

## Agents

| Agent | Purpose |
|-------|---------|
| **Ingestor** | Ingests documents (PDF, Excel, OCR) into structured data |
| **Signal Scanner** | Scans financial data for anomalies, trends, and signals |
| **Narrative** | Generates CFO-ready natural language narratives and reports |
| **Action Planner** | Suggests actions and recommendations based on detected signals |
| **Executor** | Executes planned actions (approvals, alerts, notifications) |

## Quick Start

```bash
# 1. Clone and install
cd zhenli-backend
pip install -e ".[dev]"

# 2. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 3. Start the API server
uvicorn api.main:app --reload --port 8000
```

## Configuration

Configuration is YAML-driven with environment variable interpolation:

```yaml
# config.yaml
llm_config_list:
  - model_name: "${DS_MODEL_NAME}"
    api_key: "${DS_API_KEY}"
    base_url: "${DS_BASE_URL}"
```

## Tech Stack

- **Python 3.10+**
- **FastAPI** — async REST API
- **OpenAI SDK** — LLM integration (OpenRouter compatible)
- **dill** — agent state serialization
- **pandas/numpy** — data processing
- **pdfplumber** — document parsing

## Development

```bash
# Run tests
pytest tests/ -v

# Format code
ruff check --fix .
```

## Related Repos

- **[zhenli-app](https://github.com/syncho-org/zhenli-app)** — Next.js frontend dashboard & PRD application

rehan was here