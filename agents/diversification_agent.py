"""
Diversification Agent (Explorer) - Expands search scope with related topics.
"""

import json
import asyncio
from typing import Dict, Any, List, Optional
from openai import OpenAI
from core.models import DetectionReport, DiversificationResult
from core.config import settings, get_agent_config
from utils.logger import get_logger
from utils.validators import validate_url, sanitize_text

logger = get_logger(__name__)


class DiversificationAgent:
    """
    Diversification Agent that expands search scope with related topics.
    
    Goal: Expand the user's perspective by finding overlooked but related angles.
    Input: Detection Agent's report.
    Output: Related topics, search queries, and relevant links.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Diversification Agent.
        
        Args:
            config: Agent configuration dictionary
        """
        self.config = config or get_agent_config("diversification")
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.logger = logger
        
    def diversify_search(self, detection_report: DetectionReport) -> DiversificationResult:
        """
        Generate diversified search suggestions based on detection report.
        
        Args:
            detection_report: DetectionReport from the Detection Agent
            
        Returns:
            DiversificationResult with related topics and links
        """
        self.logger.info(f"Diversifying search for topic: {detection_report.topic}")
        
        try:
            # Generate related topics and queries
            diversification_data = self._generate_diversification(detection_report)
            
            # Search for relevant links
            links = self._search_for_links(diversification_data["search_queries"])
            
            # Calculate relevance scores
            relevance_scores = self._calculate_relevance_scores(
                diversification_data["extra_topics"], 
                detection_report
            )
            
            # Create diversification result
            result = DiversificationResult(
                extra_topics=diversification_data["extra_topics"],
                links=links,
                search_queries=diversification_data["search_queries"],
                relevance_scores=relevance_scores,
                source="duckduckgo"  # Default source
            )
            
            self.logger.info(f"Diversification complete. Found {len(result.extra_topics)} topics and {len(result.links)} links")
            return result
            
        except Exception as e:
            self.logger.error(f"Error diversifying search: {str(e)}")
            raise
    
    def _generate_diversification(self, detection_report: DetectionReport) -> Dict[str, Any]:
        """
        Generate diversified topics and search queries.
        
        Args:
            detection_report: DetectionReport object
            
        Returns:
            Dictionary with extra topics and search queries
        """
        prompt = self._create_diversification_prompt(detection_report)
        
        try:
            response = self._get_openai_response(prompt)
            return self._parse_diversification_response(response)
        except Exception as e:
            self.logger.error(f"Error generating diversification: {e}")
            # Return fallback diversification
            return self._get_fallback_diversification(detection_report)
    
    def _create_diversification_prompt(self, detection_report: DetectionReport) -> List[Dict[str, str]]:
        """
        Create the diversification prompt for OpenAI.
        
        Args:
            detection_report: DetectionReport object
            
        Returns:
            List of message dictionaries
        """
        system_prompt = self.config.get("system_prompt",
            "You are a Diversification Agent that expands search scope by finding related topics and angles that users might have overlooked."
        )
        
        user_prompt = f"""
Based on the following search analysis, generate related topics and search queries that the user might not have considered:

Topic: {detection_report.topic}
Intent: {detection_report.intent.value}
Keywords: {', '.join(detection_report.keywords)}
Confidence: {detection_report.confidence}

Please provide diversification in the following JSON format:
{{
    "extra_topics": [
        "related topic 1",
        "related topic 2",
        "related topic 3",
        "related topic 4",
        "related topic 5"
    ],
    "search_queries": [
        "specific search query 1",
        "specific search query 2", 
        "specific search query 3",
        "specific search query 4",
        "specific search query 5"
    ]
}}

Guidelines:
- Extra topics should be related but different angles on the main topic
- Search queries should be specific and actionable
- Consider different aspects: cost, alternatives, risks, preparation, etc.
- For education topics, consider: scholarships, visa requirements, cultural preparation, scams, cheaper alternatives
- For travel topics, consider: budget options, timing, alternatives, safety, cultural tips
- For technology topics, consider: alternatives, learning resources, costs, career paths, tools
- Keep topics and queries concise and relevant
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
    
    def _parse_diversification_response(self, response: str) -> Dict[str, Any]:
        """
        Parse and validate the diversification response.
        
        Args:
            response: JSON response string from OpenAI
            
        Returns:
            Parsed diversification dictionary
        """
        try:
            data = json.loads(response)
            
            # Validate required fields
            if "extra_topics" not in data or "search_queries" not in data:
                raise ValueError("Missing required fields in response")
            
            # Ensure lists
            if not isinstance(data["extra_topics"], list):
                data["extra_topics"] = []
            if not isinstance(data["search_queries"], list):
                data["search_queries"] = []
            
            # Clean and limit results
            data["extra_topics"] = [
                sanitize_text(topic) for topic in data["extra_topics"][:5]
                if topic and sanitize_text(topic)
            ]
            
            data["search_queries"] = [
                sanitize_text(query) for query in data["search_queries"][:5]
                if query and sanitize_text(query)
            ]
            
            return data
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse JSON response: {e}")
            raise ValueError("Invalid JSON response from OpenAI")
        except Exception as e:
            self.logger.error(f"Error parsing diversification response: {e}")
            raise
    
    def _get_fallback_diversification(self, detection_report: DetectionReport) -> Dict[str, Any]:
        """
        Provide fallback diversification when AI generation fails.
        
        Args:
            detection_report: DetectionReport object
            
        Returns:
            Fallback diversification data
        """
        self.logger.warning("Using fallback diversification")
        
        # Generic fallback topics based on intent
        fallback_topics = {
            "education": [
                "scholarships and financial aid",
                "visa requirements and documentation",
                "cultural preparation and adaptation",
                "alternative study destinations",
                "admission scams and red flags"
            ],
            "travel": [
                "budget travel alternatives",
                "best time to visit",
                "safety and security tips",
                "cultural etiquette and customs",
                "alternative destinations"
            ],
            "technology": [
                "free alternatives and open source",
                "learning resources and courses",
                "career opportunities and paths",
                "tools and software recommendations",
                "community and networking"
            ]
        }
        
        intent = detection_report.intent.value
        topics = fallback_topics.get(intent, [
            "cost considerations",
            "alternatives and options",
            "risks and challenges",
            "preparation and planning",
            "resources and tools"
        ])
        
        # Generate search queries from topics
        queries = [f"{topic} {detection_report.topic}" for topic in topics]
        
        return {
            "extra_topics": topics,
            "search_queries": queries
        }
    
    def _search_for_links(self, search_queries: List[str]) -> List[str]:
        """
        Search for relevant links using search APIs.
        
        Args:
            search_queries: List of search queries
            
        Returns:
            List of relevant URLs
        """
        links = []
        
        # For now, use a simple approach - in the future, integrate with search APIs
        # This is a placeholder implementation
        for query in search_queries[:3]:  # Limit to 3 queries to avoid rate limits
            try:
                # Simulate search results - replace with actual search API calls
                mock_links = self._mock_search_results(query)
                links.extend(mock_links)
            except Exception as e:
                self.logger.warning(f"Failed to search for query '{query}': {e}")
        
        # Remove duplicates and validate URLs
        unique_links = []
        for link in links:
            if link not in unique_links and validate_url(link):
                unique_links.append(link)
        
        return unique_links[:10]  # Limit to 10 links
    
    def _mock_search_results(self, query: str) -> List[str]:
        """
        Mock search results for development/testing.
        
        Args:
            query: Search query
            
        Returns:
            List of mock URLs
        """
        # This is a placeholder - replace with actual search API integration
        base_urls = [
            "https://example.com/guide",
            "https://example.org/resources",
            "https://example.net/tutorial",
            "https://example.edu/information",
            "https://example.io/help"
        ]
        
        # Generate mock URLs based on query
        query_words = query.lower().split()[:2]  # Use first 2 words
        mock_links = []
        
        for i, base_url in enumerate(base_urls[:3]):
            path = "-".join(query_words) if query_words else "search"
            mock_links.append(f"{base_url}/{path}-{i+1}")
        
        return mock_links
    
    def _calculate_relevance_scores(self, topics: List[str], detection_report: DetectionReport) -> Dict[str, float]:
        """
        Calculate relevance scores for topics.
        
        Args:
            topics: List of topics
            detection_report: DetectionReport object
            
        Returns:
            Dictionary mapping topics to relevance scores
        """
        scores = {}
        
        for topic in topics:
            # Simple relevance calculation based on keyword overlap
            topic_words = set(topic.lower().split())
            keyword_words = set(detection_report.keywords)
            
            if keyword_words:
                overlap = len(topic_words.intersection(keyword_words))
                total = len(keyword_words)
                score = min(1.0, overlap / total + 0.3)  # Base score of 0.3
            else:
                score = 0.5  # Default score
            
            scores[topic] = round(score, 2)
        
        return scores
