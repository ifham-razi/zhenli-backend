"""Shared constants, types, and configuration values."""


# Agent priority levels
PRIORITY_CRITICAL = 0
PRIORITY_HIGH = 1
PRIORITY_MEDIUM = 2
PRIORITY_LOW = 3

# Default iteration limits
DEFAULT_MAX_ITERATIONS = 10
MAX_CONCURRENT_AGENTS = 3

# Supported document types for ingestion
SUPPORTED_DOCUMENT_TYPES = [
    ".pdf",
    ".xlsx",
    ".xls",
    ".csv",
    ".docx",
    ".txt",
    ".json",
]

# Agent status values
AGENT_STATUS_PENDING = "pending"
AGENT_STATUS_RUNNING = "running"
AGENT_STATUS_COMPLETED = "completed"
AGENT_STATUS_FAILED = "failed"
