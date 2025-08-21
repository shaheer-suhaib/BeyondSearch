"""
Validation utilities for BeyondSearch.
"""

import re
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse
from core.models import SearchQuery, DetectionReport, DiversificationResult


def validate_search_query(query: str) -> bool:
    """
    Validate a search query.
    
    Args:
        query: Search query string
        
    Returns:
        True if valid, False otherwise
    """
    if not query or not isinstance(query, str):
        return False
    
    # Remove whitespace and check if empty
    query = query.strip()
    if not query:
        return False
    
    # Check minimum length
    if len(query) < 2:
        return False
    
    # Check maximum length
    if len(query) > 500:
        return False
    
    return True


def validate_url(url: str) -> bool:
    """
    Validate a URL.
    
    Args:
        url: URL string
        
    Returns:
        True if valid, False otherwise
    """
    if not url or not isinstance(url, str):
        return False
    
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def validate_keywords(keywords: List[str]) -> bool:
    """
    Validate a list of keywords.
    
    Args:
        keywords: List of keyword strings
        
    Returns:
        True if valid, False otherwise
    """
    if not isinstance(keywords, list):
        return False
    
    if not keywords:
        return False
    
    for keyword in keywords:
        if not isinstance(keyword, str) or not keyword.strip():
            return False
    
    return True


def validate_relevance_score(score: float) -> bool:
    """
    Validate a relevance score.
    
    Args:
        score: Relevance score (0.0 to 1.0)
        
    Returns:
        True if valid, False otherwise
    """
    if not isinstance(score, (int, float)):
        return False
    
    return 0.0 <= score <= 1.0


def sanitize_text(text: str) -> str:
    """
    Sanitize text input.
    
    Args:
        text: Input text
        
    Returns:
        Sanitized text
    """
    if not text:
        return ""
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Remove potentially dangerous characters
    text = re.sub(r'[<>"\']', '', text)
    
    return text


def validate_detection_report(report: DetectionReport) -> List[str]:
    """
    Validate a detection report.
    
    Args:
        report: DetectionReport instance
        
    Returns:
        List of validation errors (empty if valid)
    """
    errors = []
    
    if not report.topic or not report.topic.strip():
        errors.append("Topic is required")
    
    if not validate_keywords(report.keywords):
        errors.append("Keywords must be a non-empty list of strings")
    
    if not validate_relevance_score(report.repetition_score):
        errors.append("Repetition score must be between 0.0 and 1.0")
    
    if not validate_relevance_score(report.confidence):
        errors.append("Confidence score must be between 0.0 and 1.0")
    
    return errors


def validate_diversification_result(result: DiversificationResult) -> List[str]:
    """
    Validate a diversification result.
    
    Args:
        result: DiversificationResult instance
        
    Returns:
        List of validation errors (empty if valid)
    """
    errors = []
    
    if not result.extra_topics or not isinstance(result.extra_topics, list):
        errors.append("Extra topics must be a non-empty list")
    
    if not result.links or not isinstance(result.links, list):
        errors.append("Links must be a non-empty list")
    
    # Validate URLs
    for link in result.links:
        if not validate_url(link):
            errors.append(f"Invalid URL: {link}")
    
    if not result.source or not result.source.strip():
        errors.append("Source is required")
    
    return errors


def validate_search_query_model(query_model: SearchQuery) -> List[str]:
    """
    Validate a SearchQuery model.
    
    Args:
        query_model: SearchQuery instance
        
    Returns:
        List of validation errors (empty if valid)
    """
    errors = []
    
    if not validate_search_query(query_model.query):
        errors.append("Invalid search query")
    
    if query_model.url and not validate_url(query_model.url):
        errors.append("Invalid URL")
    
    return errors


def clean_and_validate_input(
    query: str,
    url: Optional[str] = None,
    page_title: Optional[str] = None
) -> Dict[str, Any]:
    """
    Clean and validate input data.
    
    Args:
        query: Search query
        url: Optional URL
        page_title: Optional page title
        
    Returns:
        Dictionary with cleaned data and validation status
    """
    result = {
        "is_valid": True,
        "errors": [],
        "cleaned_data": {}
    }
    
    # Clean and validate query
    cleaned_query = sanitize_text(query)
    if not validate_search_query(cleaned_query):
        result["is_valid"] = False
        result["errors"].append("Invalid search query")
    else:
        result["cleaned_data"]["query"] = cleaned_query
    
    # Clean and validate URL
    if url:
        cleaned_url = url.strip()
        if not validate_url(cleaned_url):
            result["is_valid"] = False
            result["errors"].append("Invalid URL")
        else:
            result["cleaned_data"]["url"] = cleaned_url
    
    # Clean page title
    if page_title:
        result["cleaned_data"]["page_title"] = sanitize_text(page_title)
    
    return result
