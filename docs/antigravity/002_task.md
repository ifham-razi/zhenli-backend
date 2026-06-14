# Zhenli Backend — Build Tasks (Iteration 002)

## Model & Configuration Optimization
- [x] Migrate to `google/gemini-2.0-flash` for all agents (BYOK/Free tier).
- [x] Resolve OpenRouter `402` (Insufficient Credits) by adjusting `max_tokens` and model selection.
- [x] Fix `404` model endpoint issues in `.env` configuration.
- [x] Increase `max_tokens` to `8192` in `default_config.yaml` for complete reasoning traces.

## Agent Infrastructure
- [x] Implement `TraceLogger` utility in `src/utils/trace_logger.py`.
- [x] Inject `trace_logger` into `BaseAgent` code execution environment.
- [x] Ensure all agents use `trace_logger.log_trace()` for structured reasoning.
- [x] Clean up redundant executor preparation in agent subclasses.

## Tools Implementation
- [x] **Parsers**:
    - [x] Implement `ExcelParser` (pandas + openpyxl).
    - [x] Implement `CSVParser` (pandas).
    - [x] Implement `OCRParser` (placeholder for image text extraction).
- [x] **Narrator**:
    - [x] Implement `ImpactCalculator` (PKR impact & runway).
    - [x] Implement `UrgencyClassifier` (situation assessment).
- [x] **Planner**:
    - [x] Implement `RunwayProjector` (projections with savings).
- [x] **Executor**:
    - [x] Implement `WhatsAppMock` (simulated Twilio alerts).
    - [x] Implement `ERPMock` (simulated journal entries).

## Verification & Logs
- [x] Verify agent tool registration and category filtering.
- [x] Confirm agents can call new tools via `call_tool`.
- [x] Document iteration progress in `docs/antigravity/`.
