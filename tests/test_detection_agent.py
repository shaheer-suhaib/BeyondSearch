"""
Tests for the Detection Agent.
"""

import pytest
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from core.models import SearchQuery, SearchIntent
from agents.detection_agent import DetectionAgent


class TestDetectionAgent:
    """Test cases for the Detection Agent."""
    
    def setup_method(self):
        """Setup method for each test."""
        self.agent = DetectionAgent()
    
    def test_agent_initialization(self):
        """Test that the agent initializes correctly."""
        assert self.agent is not None
        assert hasattr(self.agent, 'config')
        assert hasattr(self.agent, 'client')
        assert hasattr(self.agent, 'logger')
    
    def test_analyze_query_basic(self):
        """Test basic query analysis."""
        query = SearchQuery(query="how to get admission abroad")
        
        result = self.agent.analyze_query(query)
        
        assert result is not None
        assert hasattr(result, 'topic')
        assert hasattr(result, 'intent')
        assert hasattr(result, 'keywords')
        assert hasattr(result, 'repetition_score')
        assert hasattr(result, 'confidence')
        
        # Validate intent is a valid SearchIntent
        assert isinstance(result.intent, SearchIntent)
        
        # Validate scores are between 0 and 1
        assert 0.0 <= result.repetition_score <= 1.0
        assert 0.0 <= result.confidence <= 1.0
        
        # Validate keywords is a list
        assert isinstance(result.keywords, list)
    
    def test_analyze_query_education(self):
        """Test education-related query."""
        query = SearchQuery(query="scholarships for international students")
        
        result = self.agent.analyze_query(query)
        
        assert result.topic is not None
        assert len(result.topic) > 0
        assert len(result.keywords) > 0
    
    def test_analyze_query_travel(self):
        """Test travel-related query."""
        query = SearchQuery(query="cheap flights to Japan")
        
        result = self.agent.analyze_query(query)
        
        assert result.topic is not None
        assert len(result.topic) > 0
        assert len(result.keywords) > 0
    
    def test_analyze_query_technology(self):
        """Test technology-related query."""
        query = SearchQuery(query="latest AI developments 2024")
        
        result = self.agent.analyze_query(query)
        
        assert result.topic is not None
        assert len(result.topic) > 0
        assert len(result.keywords) > 0
    
    def test_invalid_query(self):
        """Test handling of invalid queries."""
        # Test with empty query
        with pytest.raises(ValueError):
            query = SearchQuery(query="")
            self.agent.analyze_query(query)
        
        # Test with very short query
        with pytest.raises(ValueError):
            query = SearchQuery(query="a")
            self.agent.analyze_query(query)
    
    def test_query_with_metadata(self):
        """Test query analysis with additional metadata."""
        query = SearchQuery(
            query="how to get admission abroad",
            url="https://example.com/admissions",
            page_title="University Admissions Guide",
            user_id="user123",
            session_id="session456"
        )
        
        result = self.agent.analyze_query(query)
        
        assert result is not None
        assert result.topic is not None
        assert result.intent is not None
    
    def test_detect_patterns_placeholder(self):
        """Test pattern detection (placeholder functionality)."""
        queries = [
            SearchQuery(query="how to get admission abroad"),
            SearchQuery(query="scholarships for international students"),
            SearchQuery(query="visa requirements for studying abroad"),
        ]
        
        result = self.agent.detect_patterns(queries)
        
        assert result is not None
        assert 'total_queries' in result
        assert 'unique_topics' in result
        assert 'pattern_insights' in result
        
        assert result['total_queries'] == 3
        assert result['unique_topics'] == 3  # All queries are unique
