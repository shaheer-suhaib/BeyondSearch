"""
Core module for BeyondSearch three-agent workflow.
"""

from .models import (
    SearchIntent,
    DetectionReport,
    DiversificationResult,
    OutputFormat,
    SearchQuery,
    WorkflowResult,
    AgentConfig,
    WorkflowConfig,
)

from .config import (
    settings,
    get_agent_config,
    get_workflow_config,
    validate_config,
)

__all__ = [
    "SearchIntent",
    "DetectionReport", 
    "DiversificationResult",
    "OutputFormat",
    "SearchQuery",
    "WorkflowResult",
    "AgentConfig",
    "WorkflowConfig",
    "settings",
    "get_agent_config",
    "get_workflow_config",
    "validate_config",
]
