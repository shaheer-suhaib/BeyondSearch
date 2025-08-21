"""
Data models and schemas for the BeyondSearch three-agent workflow.
"""

from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class SearchIntent(str, Enum):
    """Enumeration of possible search intents."""
    EDUCATION = "education"
    TRAVEL = "travel"
    SHOPPING = "shopping"
    RESEARCH = "research"
    NEWS = "news"
    ENTERTAINMENT = "entertainment"
    HEALTH = "health"
    TECHNOLOGY = "technology"
    OTHER = "other"


class DetectionReport(BaseModel):
    """Output from the Detection Agent."""
    topic: str = Field(..., description="Main topic of the search")
    intent: SearchIntent = Field(..., description="Detected search intent")
    keywords: List[str] = Field(..., description="Extracted keywords")
    repetition_score: float = Field(..., ge=0.0, le=1.0, description="Score indicating search repetition")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence in the detection")
    timestamp: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class DiversificationResult(BaseModel):
    """Output from the Diversification Agent."""
    extra_topics: List[str] = Field(..., description="Related topics to explore")
    links: List[str] = Field(..., description="Relevant URLs found")
    search_queries: List[str] = Field(..., description="Generated search queries")
    relevance_scores: Dict[str, float] = Field(default_factory=dict, description="Relevance scores for topics")
    timestamp: datetime = Field(default_factory=datetime.now)
    source: str = Field(..., description="Source of diversification (e.g., 'duckduckgo', 'bing')")


class OutputFormat(BaseModel):
    """Output from the Output Agent."""
    title: str = Field(..., description="Main title for the output")
    summary: str = Field(..., description="Brief summary of findings")
    suggestions: List[str] = Field(..., description="Actionable suggestions")
    links: List[Dict[str, str]] = Field(..., description="Links with descriptions")
    priority_topics: List[str] = Field(..., description="High-priority topics to explore")
    timestamp: datetime = Field(default_factory=datetime.now)
    format_type: str = Field(default="notebook", description="Output format type")


class SearchQuery(BaseModel):
    """Input search query model."""
    query: str = Field(..., description="The search query text")
    url: Optional[str] = Field(None, description="URL if from browsing")
    page_title: Optional[str] = Field(None, description="Page title if from browsing")
    user_id: Optional[str] = Field(None, description="User identifier")
    session_id: Optional[str] = Field(None, description="Session identifier")
    timestamp: datetime = Field(default_factory=datetime.now)


class WorkflowResult(BaseModel):
    """Complete workflow result combining all agents."""
    search_query: SearchQuery
    detection_report: DetectionReport
    diversification_result: DiversificationResult
    output_format: OutputFormat
    processing_time: float = Field(..., description="Total processing time in seconds")
    success: bool = Field(..., description="Whether the workflow completed successfully")
    errors: List[str] = Field(default_factory=list, description="Any errors encountered")


class AgentConfig(BaseModel):
    """Configuration for individual agents."""
    name: str
    enabled: bool = True
    max_retries: int = 3
    timeout: int = 30
    model: str = "gpt-4"
    max_tokens: int = 4000
    temperature: float = 0.7
    custom_prompt: Optional[str] = None


class WorkflowConfig(BaseModel):
    """Configuration for the entire workflow."""
    agents: Dict[str, AgentConfig]
    search_apis: List[str] = Field(default=["duckduckgo"], description="Search APIs to use")
    max_diversification_results: int = 5
    min_relevance_score: float = 0.5
    enable_caching: bool = True
    cache_ttl: int = 3600  # 1 hour
