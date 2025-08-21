"""
Main workflow orchestrator for BeyondSearch three-agent system.
"""

import time
from typing import Dict, Any, Optional, List
from core.models import (
    SearchQuery, 
    DetectionReport, 
    DiversificationResult, 
    OutputFormat, 
    WorkflowResult,
    WorkflowConfig
)
from core.config import get_workflow_config
from agents import DetectionAgent, DiversificationAgent, OutputAgent
from utils.logger import get_logger
from utils.validators import clean_and_validate_input

logger = get_logger(__name__)


class BeyondSearchWorkflow:
    """
    Main workflow orchestrator that coordinates the three-agent system.
    
    Flow:
    1. Detection Agent (Watcher) - Understands user search intent
    2. Diversification Agent (Explorer) - Expands search scope
    3. Output Agent (Presenter) - Delivers formatted results
    """
    
    def __init__(self, config: Optional[WorkflowConfig] = None):
        """
        Initialize the BeyondSearch workflow.
        
        Args:
            config: Workflow configuration
        """
        self.config = config or WorkflowConfig(**get_workflow_config())
        self.detection_agent = DetectionAgent()
        self.diversification_agent = DiversificationAgent()
        self.output_agent = OutputAgent()
        self.logger = logger
        
    def process_search(
        self, 
        query: str, 
        url: Optional[str] = None, 
        page_title: Optional[str] = None,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        format_type: str = "notebook"
    ) -> WorkflowResult:
        """
        Process a search query through the complete three-agent workflow.
        
        Args:
            query: Search query string
            url: Optional URL if from browsing
            page_title: Optional page title if from browsing
            user_id: Optional user identifier
            session_id: Optional session identifier
            format_type: Output format type ("notebook", "notification", "dashboard")
            
        Returns:
            WorkflowResult with complete analysis
        """
        start_time = time.time()
        errors = []
        
        try:
            self.logger.info(f"Starting workflow for query: {query}")
            
            # Step 1: Validate and clean input
            validation_result = clean_and_validate_input(query, url, page_title)
            if not validation_result["is_valid"]:
                errors.extend(validation_result["errors"])
                raise ValueError(f"Input validation failed: {', '.join(errors)}")
            
            # Create SearchQuery object
            search_query = SearchQuery(
                query=validation_result["cleaned_data"]["query"],
                url=validation_result["cleaned_data"].get("url"),
                page_title=validation_result["cleaned_data"].get("page_title"),
                user_id=user_id,
                session_id=session_id
            )
            
            # Step 2: Detection Agent - Understand intent
            self.logger.info("Step 1: Running Detection Agent")
            detection_report = self.detection_agent.analyze_query(search_query)
            
            # Step 3: Diversification Agent - Expand scope
            self.logger.info("Step 2: Running Diversification Agent")
            diversification_result = self.diversification_agent.diversify_search(detection_report)
            
            # Step 4: Output Agent - Format results
            self.logger.info("Step 3: Running Output Agent")
            output_format = self.output_agent.format_output(
                detection_report, 
                diversification_result, 
                format_type
            )
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Create workflow result
            result = WorkflowResult(
                search_query=search_query,
                detection_report=detection_report,
                diversification_result=diversification_result,
                output_format=output_format,
                processing_time=processing_time,
                success=True,
                errors=errors
            )
            
            self.logger.info(f"Workflow completed successfully in {processing_time:.2f} seconds")
            return result
            
        except Exception as e:
            processing_time = time.time() - start_time
            errors.append(str(e))
            self.logger.error(f"Workflow failed after {processing_time:.2f} seconds: {str(e)}")
            
            # Return partial result with error information
            return WorkflowResult(
                search_query=SearchQuery(query=query, url=url, page_title=page_title),
                detection_report=DetectionReport(
                    topic="error",
                    intent="other",
                    keywords=[],
                    repetition_score=0.0,
                    confidence=0.0
                ),
                diversification_result=DiversificationResult(
                    extra_topics=[],
                    links=[],
                    search_queries=[],
                    source="error"
                ),
                output_format=OutputFormat(
                    title="Error occurred",
                    summary="An error occurred during processing",
                    suggestions=["Please try again"],
                    links=[],
                    priority_topics=[]
                ),
                processing_time=processing_time,
                success=False,
                errors=errors
            )
    
    def process_batch(self, queries: List[str]) -> List[WorkflowResult]:
        """
        Process multiple search queries in batch.
        
        Args:
            queries: List of search query strings
            
        Returns:
            List of WorkflowResult objects
        """
        self.logger.info(f"Processing batch of {len(queries)} queries")
        results = []
        
        for i, query in enumerate(queries, 1):
            self.logger.info(f"Processing query {i}/{len(queries)}: {query}")
            try:
                result = self.process_search(query)
                results.append(result)
            except Exception as e:
                self.logger.error(f"Failed to process query {i}: {str(e)}")
                # Add error result
                results.append(WorkflowResult(
                    search_query=SearchQuery(query=query),
                    detection_report=DetectionReport(
                        topic="error",
                        intent="other",
                        keywords=[],
                        repetition_score=0.0,
                        confidence=0.0
                    ),
                    diversification_result=DiversificationResult(
                        extra_topics=[],
                        links=[],
                        search_queries=[],
                        source="error"
                    ),
                    output_format=OutputFormat(
                        title="Error occurred",
                        summary="An error occurred during processing",
                        suggestions=["Please try again"],
                        links=[],
                        priority_topics=[]
                    ),
                    processing_time=0.0,
                    success=False,
                    errors=[str(e)]
                ))
        
        return results
    
    def get_workflow_status(self) -> Dict[str, Any]:
        """
        Get current workflow status and configuration.
        
        Returns:
            Dictionary with workflow status information
        """
        return {
            "workflow_name": "BeyondSearch Three-Agent Workflow",
            "agents": {
                "detection": {
                    "name": "Detection Agent (Watcher)",
                    "enabled": self.config.agents["detection"].enabled,
                    "model": self.config.agents["detection"].model
                },
                "diversification": {
                    "name": "Diversification Agent (Explorer)",
                    "enabled": self.config.agents["diversification"].enabled,
                    "model": self.config.agents["diversification"].model
                },
                "output": {
                    "name": "Output Agent (Presenter)",
                    "enabled": self.config.agents["output"].enabled,
                    "model": self.config.agents["output"].model
                }
            },
            "search_apis": self.config.search_apis,
            "max_diversification_results": self.config.max_diversification_results,
            "min_relevance_score": self.config.min_relevance_score,
            "enable_caching": self.config.enable_caching
        }
    
    def display_notebook_result(self, result: WorkflowResult) -> str:
        """
        Display workflow result in notebook format.
        
        Args:
            result: WorkflowResult object
            
        Returns:
            Formatted string for notebook display
        """
        if not result.success:
            return f"""
❌ Workflow Error

An error occurred during processing:
{chr(10).join(f"• {error}" for error in result.errors)}

Processing time: {result.processing_time:.2f} seconds
"""
        
        # Use the output agent's display method
        display_text = self.output_agent.display_notebook_output(result.output_format)
        
        # Add workflow metadata
        display_text += f"""

---
Workflow Information:
• Processing time: {result.processing_time:.2f} seconds
• Detection confidence: {result.detection_report.confidence:.2f}
• Topics found: {len(result.diversification_result.extra_topics)}
• Links found: {len(result.diversification_result.links)}
"""
        
        return display_text
    
    def get_detailed_analysis(self, result: WorkflowResult) -> Dict[str, Any]:
        """
        Get detailed analysis from workflow result.
        
        Args:
            result: WorkflowResult object
            
        Returns:
            Dictionary with detailed analysis
        """
        return {
            "workflow_success": result.success,
            "processing_time": result.processing_time,
            "errors": result.errors,
            "detection": {
                "topic": result.detection_report.topic,
                "intent": result.detection_report.intent.value,
                "keywords": result.detection_report.keywords,
                "repetition_score": result.detection_report.repetition_score,
                "confidence": result.detection_report.confidence,
                "metadata": result.detection_report.metadata
            },
            "diversification": {
                "extra_topics": result.diversification_result.extra_topics,
                "search_queries": result.diversification_result.search_queries,
                "relevance_scores": result.diversification_result.relevance_scores,
                "source": result.diversification_result.source,
                "links": result.diversification_result.links
            },
            "output": {
                "title": result.output_format.title,
                "summary": result.output_format.summary,
                "suggestions": result.output_format.suggestions,
                "links": result.output_format.links,
                "priority_topics": result.output_format.priority_topics,
                "format_type": result.output_format.format_type
            }
        }
