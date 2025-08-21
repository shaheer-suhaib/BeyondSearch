"""
Basic usage example for BeyondSearch three-agent workflow.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from core.models import SearchQuery
from core.workflow import BeyondSearchWorkflow
from utils.logger import setup_logger


def main():
    """Run a basic example of the BeyondSearch workflow."""
    
    # Setup logging
    setup_logger(level="INFO")
    print("🚀 BeyondSearch Three-Agent Workflow - Basic Example\n")
    
    # Initialize the workflow
    try:
        workflow = BeyondSearchWorkflow()
        print("✅ Workflow initialized successfully")
        
        # Get workflow status
        status = workflow.get_workflow_status()
        print(f"\n📊 Workflow Status:")
        print(f"  • Name: {status['workflow_name']}")
        print(f"  • Agents: {len(status['agents'])}")
        print(f"  • Search APIs: {', '.join(status['search_apis'])}")
        
    except Exception as e:
        print(f"❌ Failed to initialize workflow: {e}")
        return
    
    # Test queries
    test_queries = [
        "how to get admission abroad",
        "scholarships for international students",
        "best universities in Europe for computer science",
        "cheap flights to Japan",
        "latest AI developments 2024"
    ]
    
    print(f"\n🧪 Testing with {len(test_queries)} queries:\n")
    
    for i, query in enumerate(test_queries, 1):
        print(f"Query {i}: '{query}'")
        print("-" * 50)
        
        try:
            # Process the query through the complete workflow
            result = workflow.process_search(query)
            
            if result.success:
                # Display the result
                display_text = workflow.display_notebook_result(result)
                print(display_text)
                
                # Show detailed analysis
                detailed = workflow.get_detailed_analysis(result)
                print(f"🔍 Detailed Analysis:")
                print(f"  • Detection Topic: {detailed['detection']['topic']}")
                print(f"  • Detection Intent: {detailed['detection']['intent']}")
                print(f"  • Diversification Topics: {len(detailed['diversification']['extra_topics'])}")
                print(f"  • Links Found: {len(detailed['diversification']['links'])}")
                
            else:
                print(f"❌ Workflow failed: {', '.join(result.errors)}")
                
        except Exception as e:
            print(f"❌ Error processing query: {e}")
        
        print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    main()
