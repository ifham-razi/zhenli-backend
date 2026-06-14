"""Basic tests for the Zhenli backend infrastructure."""

import os


def test_tool_registry_imports():
    """Verify the tool registry can be imported and lists tools."""
    from src.tools import get_tool_categories, list_tools

    tools = list_tools()
    categories = get_tool_categories()

    assert isinstance(tools, list)
    assert isinstance(categories, dict)
    assert 'parsers' in categories


def test_tool_base_classes():
    """Verify Tool and ToolResult base classes work."""
    from src.tools.base import ToolResult

    result = ToolResult(
        name="test_result",
        description="A test result",
        data={"key": "value"},
        source="test"
    )

    assert result.name == "test_result"
    assert result.description == "A test result"
    assert result.data == {"key": "value"}
    assert str(result)  # Should not raise


def test_logger():
    """Verify the logger can be instantiated."""
    from src.utils.logger import get_logger

    logger = get_logger()
    assert logger is not None

    # Should not raise
    logger.set_agent_context('test_agent', 'test')
    logger.info("Test log message")
    logger.clear_agent_context()


def test_agent_registry():
    """Verify all agents are registered after import."""
    # Import agents to trigger registration
    from src.agents.base_agent import _AGENT_REGISTRY

    assert 'ingestor' in _AGENT_REGISTRY
    assert 'signal_scanner' in _AGENT_REGISTRY
    assert 'narrative' in _AGENT_REGISTRY
    assert 'action_planner' in _AGENT_REGISTRY
    assert 'executor' in _AGENT_REGISTRY


def test_rate_limiter():
    """Verify the rate limiter can be instantiated."""
    from src.utils.rate_limiter import RateLimiter

    limiter = RateLimiter({"test_service": 1.0})
    assert limiter is not None
    limiter.set_interval("new_service", 0.5)


def test_async_bridge():
    """Verify the async bridge can be created."""
    from src.utils.async_bridge import AsyncBridge

    bridge = AsyncBridge(timeout=5.0)
    assert bridge is not None
    bridge.shutdown()


def test_shared_constants():
    """Verify shared constants are importable."""
    from shared.constants import (
        DEFAULT_MAX_ITERATIONS,
        PRIORITY_CRITICAL,
        PRIORITY_HIGH,
        PRIORITY_LOW,
        PRIORITY_MEDIUM,
        SUPPORTED_DOCUMENT_TYPES,
    )

    assert PRIORITY_CRITICAL < PRIORITY_HIGH < PRIORITY_MEDIUM < PRIORITY_LOW
    assert DEFAULT_MAX_ITERATIONS == 10
    assert ".pdf" in SUPPORTED_DOCUMENT_TYPES


def test_demo_data_exists():
    """Verify demo data fixture exists."""
    import json

    demo_path = os.path.join(os.path.dirname(__file__), '..', 'demo_data', 'sample_pnl.json')
    assert os.path.exists(demo_path), f"Demo data not found at {demo_path}"

    with open(demo_path, 'r') as f:
        data = json.load(f)

    assert 'income_statement' in data
    assert 'balance_sheet' in data
    assert 'cash_flow' in data
    assert 'kpis' in data
