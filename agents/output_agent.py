"""
Output Agent (Presenter) - Delivers results in a user-friendly format.
"""

import json
from typing import Dict, Any, List, Optional
from openai import OpenAI
from core.models import DetectionReport, DiversificationResult, OutputFormat
from core.config import settings, get_agent_config
from utils.logger import get_logger
from utils.validators import sanitize_text

logger = get_logger(__name__)


class OutputAgent:
    """
    Output Agent that formats and presents search insights.
    
    Goal: Deliver results back to the user in a helpful, minimal way.
    Input: Diversification Agent's package.
    Output: Formatted insights and suggestions.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Output Agent.
        
        Args:
            config: Agent configuration dictionary
        """
        self.config = config or get_agent_config("output")
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.logger = logger
        
    def format_output(
        self, 
        detection_report: DetectionReport, 
        diversification_result: DiversificationResult,
        format_type: str = "notebook"
    ) -> OutputFormat:
        """
        Format the combined results into a user-friendly output.
        
        Args:
            detection_report: DetectionReport from Detection Agent
            diversification_result: DiversificationResult from Diversification Agent
            format_type: Type of output format ("notebook", "notification", "dashboard")
            
        Returns:
            OutputFormat with formatted results
        """
        self.logger.info(f"Formatting output for topic: {detection_report.topic}")
        
        try:
            # Generate formatted output
            formatted_data = self._generate_formatted_output(
                detection_report, 
                diversification_result, 
                format_type
            )
            
            # Create output format
            output = OutputFormat(
                title=formatted_data["title"],
                summary=formatted_data["summary"],
                suggestions=formatted_data["suggestions"],
                links=formatted_data["links"],
                priority_topics=formatted_data["priority_topics"],
                format_type=format_type
            )
            
            self.logger.info(f"Output formatting complete. Title: {output.title}")
            return output
            
        except Exception as e:
            self.logger.error(f"Error formatting output: {str(e)}")
            raise
    
    def _generate_formatted_output(
        self, 
        detection_report: DetectionReport, 
        diversification_result: DiversificationResult,
        format_type: str
    ) -> Dict[str, Any]:
        """
        Generate formatted output using OpenAI.
        
        Args:
            detection_report: DetectionReport object
            diversification_result: DiversificationResult object
            format_type: Output format type
            
        Returns:
            Dictionary with formatted output data
        """
        prompt = self._create_formatting_prompt(
            detection_report, 
            diversification_result, 
            format_type
        )
        
        try:
            response = self._get_openai_response(prompt)
            return self._parse_formatting_response(response)
        except Exception as e:
            self.logger.error(f"Error generating formatted output: {e}")
            # Return fallback formatting
            return self._get_fallback_formatting(
                detection_report, 
                diversification_result, 
                format_type
            )
    
    def _create_formatting_prompt(
        self, 
        detection_report: DetectionReport, 
        diversification_result: DiversificationResult,
        format_type: str
    ) -> List[Dict[str, str]]:
        """
        Create the formatting prompt for OpenAI.
        
        Args:
            detection_report: DetectionReport object
            diversification_result: DiversificationResult object
            format_type: Output format type
            
        Returns:
            List of message dictionaries
        """
        system_prompt = self.config.get("system_prompt",
            "You are an Output Agent that formats and presents search insights in a user-friendly way."
        )
        
        user_prompt = f"""
Format the following search analysis and diversification results into a user-friendly output:

ORIGINAL SEARCH:
Topic: {detection_report.topic}
Intent: {detection_report.intent.value}
Keywords: {', '.join(detection_report.keywords)}
Confidence: {detection_report.confidence}

DIVERSIFICATION RESULTS:
Extra Topics: {', '.join(diversification_result.extra_topics)}
Links: {', '.join(diversification_result.links[:3])}  # Show first 3 links
Relevance Scores: {diversification_result.relevance_scores}

Format Type: {format_type}

Please provide formatted output in the following JSON format:
{{
    "title": "engaging title for the output",
    "summary": "brief 2-3 sentence summary of findings",
    "suggestions": [
        "actionable suggestion 1",
        "actionable suggestion 2",
        "actionable suggestion 3"
    ],
    "links": [
        {{
            "url": "https://example.com",
            "description": "brief description of what this link offers"
        }}
    ],
    "priority_topics": [
        "high priority topic 1",
        "high priority topic 2",
        "high priority topic 3"
    ]
}}

Guidelines:
- Title should be engaging and relevant to the search topic
- Summary should be concise and highlight key insights
- Suggestions should be actionable and specific
- Links should include brief descriptions of what users will find
- Priority topics should be the most important related areas to explore
- Keep everything concise and user-friendly
- For notebook format, focus on clear, structured presentation
- For notification format, be brief and attention-grabbing
- For dashboard format, provide comprehensive overview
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
    
    def _parse_formatting_response(self, response: str) -> Dict[str, Any]:
        """
        Parse and validate the formatting response.
        
        Args:
            response: JSON response string from OpenAI
            
        Returns:
            Parsed formatting dictionary
        """
        try:
            data = json.loads(response)
            
            # Validate required fields
            required_fields = ["title", "summary", "suggestions", "links", "priority_topics"]
            for field in required_fields:
                if field not in data:
                    raise ValueError(f"Missing required field: {field}")
            
            # Ensure lists
            if not isinstance(data["suggestions"], list):
                data["suggestions"] = []
            if not isinstance(data["links"], list):
                data["links"] = []
            if not isinstance(data["priority_topics"], list):
                data["priority_topics"] = []
            
            # Clean and limit results
            data["suggestions"] = [
                sanitize_text(suggestion) for suggestion in data["suggestions"][:5]
                if suggestion and sanitize_text(suggestion)
            ]
            
            data["priority_topics"] = [
                sanitize_text(topic) for topic in data["priority_topics"][:5]
                if topic and sanitize_text(topic)
            ]
            
            # Clean links
            cleaned_links = []
            for link in data["links"][:5]:
                if isinstance(link, dict) and "url" in link and "description" in link:
                    cleaned_links.append({
                        "url": link["url"],
                        "description": sanitize_text(link["description"])
                    })
            data["links"] = cleaned_links
            
            return data
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse JSON response: {e}")
            raise ValueError("Invalid JSON response from OpenAI")
        except Exception as e:
            self.logger.error(f"Error parsing formatting response: {e}")
            raise
    
    def _get_fallback_formatting(
        self, 
        detection_report: DetectionReport, 
        diversification_result: DiversificationResult,
        format_type: str
    ) -> Dict[str, Any]:
        """
        Provide fallback formatting when AI generation fails.
        
        Args:
            detection_report: DetectionReport object
            diversification_result: DiversificationResult object
            format_type: Output format type
            
        Returns:
            Fallback formatting data
        """
        self.logger.warning("Using fallback formatting")
        
        # Create basic formatting
        title = f"I see you're exploring '{detection_report.topic}'"
        
        summary = f"Based on your search for '{detection_report.topic}', here are some related areas you might want to explore."
        
        suggestions = [
            f"Research {topic}" for topic in diversification_result.extra_topics[:3]
        ]
        
        links = []
        for i, link in enumerate(diversification_result.links[:3]):
            links.append({
                "url": link,
                "description": f"Resource {i+1} for {detection_report.topic}"
            })
        
        priority_topics = diversification_result.extra_topics[:3]
        
        return {
            "title": title,
            "summary": summary,
            "suggestions": suggestions,
            "links": links,
            "priority_topics": priority_topics
        }
    
    def display_notebook_output(self, output_format: OutputFormat) -> str:
        """
        Display output in notebook format.
        
        Args:
            output_format: OutputFormat object
            
        Returns:
            Formatted string for notebook display
        """
        display_text = f"""
{output_format.title}

{output_format.summary}

Here are some related areas you might not have checked:
"""
        
        for i, suggestion in enumerate(output_format.suggestions, 1):
            display_text += f"{i}. {suggestion}\n"
        
        if output_format.links:
            display_text += "\nUseful links:\n"
            for i, link in enumerate(output_format.links, 1):
                display_text += f"{i}. {link['description']}: {link['url']}\n"
        
        if output_format.priority_topics:
            display_text += "\nPriority topics to explore:\n"
            for i, topic in enumerate(output_format.priority_topics, 1):
                display_text += f"{i}. {topic}\n"
        
        return display_text
    
    def display_notification_output(self, output_format: OutputFormat) -> str:
        """
        Display output in notification format.
        
        Args:
            output_format: OutputFormat object
            
        Returns:
            Formatted string for notification display
        """
        return f"""
🔍 {output_format.title}

{output_format.summary}

💡 Top suggestions:
{chr(10).join(f"• {suggestion}" for suggestion in output_format.suggestions[:2])}

🔗 Quick links:
{chr(10).join(f"• {link['description']}" for link in output_format.links[:2])}
"""
    
    def display_dashboard_output(self, output_format: OutputFormat) -> Dict[str, Any]:
        """
        Display output in dashboard format.
        
        Args:
            output_format: OutputFormat object
            
        Returns:
            Dictionary for dashboard display
        """
        return {
            "title": output_format.title,
            "summary": output_format.summary,
            "suggestions": output_format.suggestions,
            "links": output_format.links,
            "priority_topics": output_format.priority_topics,
            "timestamp": output_format.timestamp.isoformat(),
            "format_type": output_format.format_type
        }
