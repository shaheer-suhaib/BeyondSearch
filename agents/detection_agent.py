"""
Detection Agent (Watcher) - Understands user search intent and patterns.
"""

import json
import re
from typing import Dict, Any, List, Optional
from openai import OpenAI
from core.models import SearchQuery, DetectionReport, SearchIntent
from core.config import settings, get_agent_config
from utils.logger import get_logger
from utils.validators import validate_search_query, sanitize_text

logger = get_logger(__name__)


class DetectionAgent:
    """
    Detection Agent that analyzes search queries to understand user intent.
    
    Goal: Understand what the user is currently searching or browsing.
    Input: Search query, URL, or page title/content.
    Output: Structured report with topic, intent, keywords, and repetition score.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Detection Agent.
        
        Args:
            config: Agent configuration dictionary
        """
        self.config = config or get_agent_config("detection")
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.logger = logger
        
    def analyze_query(self, search_query: SearchQuery) -> DetectionReport:
        """
        Analyze a search query to extract intent and patterns.
        
        Args:
            search_query: SearchQuery object containing query and metadata
            
        Returns:
            DetectionReport with analysis results
        """
        self.logger.info(f"Analyzing query: {search_query.query}")
        
        # Validate input
        if not validate_search_query(search_query.query):
            raise ValueError("Invalid search query provided")
        
        # Prepare context for analysis
        context = self._prepare_context(search_query)
        
        # Generate analysis prompt
        prompt = self._create_analysis_prompt(context)
        
        try:
            # Get analysis from OpenAI
            response = self._get_openai_response(prompt)
            
            # Parse and validate response
            analysis = self._parse_analysis_response(response)
            
            # Create detection report
            report = DetectionReport(
                topic=analysis["topic"],
                intent=SearchIntent(analysis["intent"]),
                keywords=analysis["keywords"],
                repetition_score=analysis["repetition_score"],
                confidence=analysis["confidence"],
                metadata=analysis.get("metadata", {})
            )
            
            self.logger.info(f"Analysis complete. Topic: {report.topic}, Intent: {report.intent}")
            return report
            
        except Exception as e:
            self.logger.error(f"Error analyzing query: {str(e)}")
            raise
    
    def _prepare_context(self, search_query: SearchQuery) -> Dict[str, Any]:
        """
        Prepare context information for analysis.
        
        Args:
            search_query: SearchQuery object
            
        Returns:
            Context dictionary
        """
        context = {
            "query": search_query.query,
            "timestamp": search_query.timestamp.isoformat(),
        }
        
        if search_query.url:
            context["url"] = search_query.url
            
        if search_query.page_title:
            context["page_title"] = search_query.page_title
            
        if search_query.user_id:
            context["user_id"] = search_query.user_id
            
        if search_query.session_id:
            context["session_id"] = search_query.session_id
            
        return context
    
    def _create_analysis_prompt(self, context: Dict[str, Any]) -> str:
        """
        Create the analysis prompt for OpenAI.
        
        Args:
            context: Context information
            
        Returns:
            Formatted prompt string
        """
        system_prompt = self.config.get("system_prompt", 
            "You are a Detection Agent that analyzes search queries to understand user intent and extract key information."
        )
        
        user_prompt = f"""
Analyze the following search query and provide a structured analysis:

Query: {context['query']}
Timestamp: {context['timestamp']}
{f"URL: {context.get('url', 'N/A')}" if context.get('url') else ""}
{f"Page Title: {context.get('page_title', 'N/A')}" if context.get('page_title') else ""}

Please provide your analysis in the following JSON format:
{{
    "topic": "main topic of the search",
    "intent": "education|travel|shopping|research|news|entertainment|health|technology|other",
    "keywords": ["keyword1", "keyword2", "keyword3"],
    "repetition_score": 0.0-1.0,
    "confidence": 0.0-1.0,
    "metadata": {{
        "additional_insights": "any additional observations"
    }}
}}

Guidelines:
- Topic should be a concise phrase describing the main subject
- Intent should match one of the predefined categories
- Keywords should be relevant terms extracted from the query
- Repetition score indicates how likely this is a repeated search pattern (0.0 = unique, 1.0 = very common)
- Confidence indicates your certainty in the analysis (0.0 = uncertain, 1.0 = very confident)
"""
        
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    
    def _get_openai_response(self, messages: List[Dict[str, str]]) -> str:
        """
        Get response from OpenAI API.
        
        Args:
            messages: List of message dictionaries
            
        Returns:
            Response content string
        """
        response = self.client.chat.completions.create(
            model=self.config["model"],
            messages=messages,
            max_tokens=self.config["max_tokens"],
            temperature=self.config["temperature"],
            response_format={"type": "json_object"}
        )
        
        return response.choices[0].message.content
    
    def _parse_analysis_response(self, response: str) -> Dict[str, Any]:
        """
        Parse and validate the analysis response.
        
        Args:
            response: JSON response string from OpenAI
            
        Returns:
            Parsed analysis dictionary
        """
        try:
            analysis = json.loads(response)
            
            # Validate required fields
            required_fields = ["topic", "intent", "keywords", "repetition_score", "confidence"]
            for field in required_fields:
                if field not in analysis:
                    raise ValueError(f"Missing required field: {field}")
            
            # Validate intent
            valid_intents = [intent.value for intent in SearchIntent]
            if analysis["intent"] not in valid_intents:
                analysis["intent"] = "other"
            
            # Validate scores
            analysis["repetition_score"] = max(0.0, min(1.0, float(analysis["repetition_score"])))
            analysis["confidence"] = max(0.0, min(1.0, float(analysis["confidence"])))
            
            # Validate keywords
            if not isinstance(analysis["keywords"], list):
                analysis["keywords"] = []
            
            # Clean keywords
            analysis["keywords"] = [
                sanitize_text(keyword) for keyword in analysis["keywords"] 
                if keyword and sanitize_text(keyword)
            ]
            
            return analysis
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse JSON response: {e}")
            raise ValueError("Invalid JSON response from OpenAI")
        except Exception as e:
            self.logger.error(f"Error parsing analysis response: {e}")
            raise
    
    def detect_patterns(self, queries: List[SearchQuery]) -> Dict[str, Any]:
        """
        Detect patterns across multiple queries (for future use).
        
        Args:
            queries: List of search queries
            
        Returns:
            Pattern analysis results
        """
        # This is a placeholder for future pattern detection functionality
        self.logger.info(f"Analyzing patterns across {len(queries)} queries")
        
        # For now, return basic statistics
        return {
            "total_queries": len(queries),
            "unique_topics": len(set(q.query for q in queries)),
            "common_intents": {},
            "pattern_insights": "Pattern detection not yet implemented"
        }
