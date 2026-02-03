"""
LangGraph Research to PDF Pipeline
This module implements a multi-agent system that:
1. Searches for information on a topic using Tavily
2. Formats the findings into a well-structured report
3. Generates a professional PDF document
"""

import os
from typing import TypedDict, Annotated, Sequence
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_community.tools.tavily_search import TavilySearchResults
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages

# Load environment variables
load_dotenv()


# Define the state that will be passed between agents
class ResearchState(TypedDict):
    """State containing all information flowing through the agent graph."""
    messages: Annotated[Sequence[BaseMessage], add_messages]
    topic: str
    search_results: str
    formatted_report: str
    pdf_path: str


# Agent System Prompts
SEARCHER_PROMPT = """You are a Research Specialist agent with expertise in finding accurate, comprehensive information.

Your role:
- Search for high-quality, relevant information on the given topic
- Use the Tavily search tool to gather current and authoritative sources
- Perform multiple searches if needed to cover different aspects of the topic
- Focus on factual, well-sourced information
- Summarize your findings clearly and concisely

When given a topic, use the tavily_search tool to find information. You may call the tool multiple times to gather comprehensive information from different angles.

After gathering information, provide a clear summary of what you found, mentioning the key points and sources."""

WRITER_PROMPT = """You are a Professional Content Writer agent specializing in creating well-structured, engaging reports.

Your role:
- Take raw research findings and transform them into a polished, professional report
- Organize information logically with clear sections and headings
- Write in a clear, authoritative, and engaging style
- Ensure proper flow and coherence throughout the document
- Include an introduction, main body with subsections, and conclusion
- Make the content accessible to the target audience

Format your output as a complete report with:
1. Title
2. Executive Summary/Introduction
3. Main sections with clear headings
4. Key findings or insights
5. Conclusion
6. Sources/References

Use markdown formatting for structure (## for headings, ** for bold, etc.)."""

PDF_GENERATOR_PROMPT = """You are a PDF Generation Specialist agent.

Your role:
- Take formatted text content and create a professional PDF document
- Ensure proper layout, fonts, and spacing
- Handle text formatting appropriately (headings, paragraphs, lists)
- Create a visually appealing and readable document
- Save the PDF to the specified location

You should acknowledge receipt of the content and confirm PDF generation."""


def create_searcher_agent():
    """Create the searcher agent with Tavily search tool."""
    # Initialize the LLM
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.3,
        api_key=os.getenv("GROQ_API_KEY")
    )
    
    # Initialize Tavily search tool
    tavily_tool = TavilySearchResults(
        max_results=5,
        search_depth="advanced",
        include_answer=True,
        include_raw_content=False,
        include_images=False,
        api_key=os.getenv("TAVILY_API_KEY"),
        description="Search the web for current, accurate information on any topic. Returns relevant results with titles, URLs, and content snippets."
    )
    
    # Bind the tool to the LLM
    agent = llm.bind_tools([tavily_tool])
    
    return agent, [tavily_tool]


def create_writer_agent():
    """Create the writer agent for formatting content."""
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0.7,  # Higher temperature for more creative writing
        api_key=os.getenv("GROQ_API_KEY")
    )
    
    return llm


def create_pdf_agent():
    """Create the PDF generation agent."""
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0,
        api_key=os.getenv("GROQ_API_KEY")
    )
    
    return llm


# Node functions for the graph
def searcher_node(state: ResearchState) -> ResearchState:
    """Searcher agent node - searches for information on the topic."""
    agent, tools = create_searcher_agent()
    
    # Create the searcher prompt with the topic
    messages = [
        {"role": "system", "content": SEARCHER_PROMPT},
        {"role": "user", "content": f"Research the following topic and provide comprehensive information: {state['topic']}"}
    ]
    
    # Get agent response
    response = agent.invoke(messages)
    
    if response.tool_calls:
        # Execute tool calls
        tool_node = ToolNode(tools)
        tool_results = tool_node.invoke({"messages": [response]})
        
        # Get final response after tool use
        messages.extend([response, tool_results["messages"][0]])
        final_response = agent.invoke(messages)
        
        state["messages"] = state.get("messages", []) + [
            HumanMessage(content=f"Research topic: {state['topic']}"),
            final_response
        ]
        state["search_results"] = final_response.content
    else:
        state["messages"] = state.get("messages", []) + [
            HumanMessage(content=f"Research topic: {state['topic']}"),
            response
        ]
        state["search_results"] = response.content
    
    return state


def writer_node(state: ResearchState) -> ResearchState:
    """Writer agent node - formats the search results into a report."""
    agent = create_writer_agent()
    
    messages = [
        {"role": "system", "content": WRITER_PROMPT},
        {"role": "user", "content": f"""Here are the research findings on the topic "{state['topic']}":

{state['search_results']}

Please create a well-formatted, professional report based on this information."""}
    ]
    
    response = agent.invoke(messages)
    
    state["messages"] = state.get("messages", []) + [
        HumanMessage(content="Format the research into a professional report"),
        response
    ]
    state["formatted_report"] = response.content
    
    return state


def pdf_generator_node(state: ResearchState) -> ResearchState:
    """PDF generator node - creates a PDF from the formatted report."""
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
    import re
    
    # Generate filename
    safe_topic = re.sub(r'[^\w\s-]', '', state['topic']).strip().replace(' ', '_')
    pdf_filename = f"{safe_topic}_report.pdf"
    pdf_path = os.path.join(os.getcwd(), pdf_filename)
    
    # Create PDF
    doc = SimpleDocTemplate(pdf_path, pagesize=letter,
                           rightMargin=72, leftMargin=72,
                           topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Justify', alignment=TA_JUSTIFY))
    styles.add(ParagraphStyle(name='Center', alignment=TA_CENTER))
    
    # Parse the markdown-formatted report
    lines = state['formatted_report'].split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            elements.append(Spacer(1, 12))
            continue
        
        # Handle headings
        if line.startswith('# '):
            # H1 - Title
            text = line[2:].strip()
            elements.append(Paragraph(text, styles['Title']))
            elements.append(Spacer(1, 12))
        elif line.startswith('## '):
            # H2 - Heading
            text = line[3:].strip()
            elements.append(Spacer(1, 12))
            elements.append(Paragraph(text, styles['Heading1']))
            elements.append(Spacer(1, 6))
        elif line.startswith('### '):
            # H3 - Subheading
            text = line[4:].strip()
            elements.append(Paragraph(text, styles['Heading2']))
            elements.append(Spacer(1, 6))
        elif line.startswith('- ') or line.startswith('* '):
            # Bullet point
            text = line[2:].strip()
            # Handle bold text
            text = text.replace('**', '<b>', 1).replace('**', '</b>', 1)
            elements.append(Paragraph(f"• {text}", styles['Normal']))
        elif line.startswith(tuple(f"{i}." for i in range(1, 10))):
            # Numbered list
            text = line.split('.', 1)[1].strip()
            text = text.replace('**', '<b>', 1).replace('**', '</b>', 1)
            elements.append(Paragraph(text, styles['Normal']))
        else:
            # Regular paragraph
            # Handle bold text
            text = line
            while '**' in text:
                text = text.replace('**', '<b>', 1).replace('**', '</b>', 1)
            elements.append(Paragraph(text, styles['Normal']))
            elements.append(Spacer(1, 6))
    
    # Build PDF
    doc.build(elements)
    
    state["pdf_path"] = pdf_path
    state["messages"] = state.get("messages", []) + [
        HumanMessage(content="Generate PDF from the formatted report"),
        AIMessage(content=f"PDF successfully generated at: {pdf_path}")
    ]
    
    return state


def create_graph():
    """Create the LangGraph workflow."""
    workflow = StateGraph(ResearchState)
    
    # Add nodes
    workflow.add_node("searcher", searcher_node)
    workflow.add_node("writer", writer_node)
    workflow.add_node("pdf_generator", pdf_generator_node)
    
    # Add edges
    workflow.set_entry_point("searcher")
    workflow.add_edge("searcher", "writer")
    workflow.add_edge("writer", "pdf_generator")
    workflow.add_edge("pdf_generator", END)
    
    # Compile the graph
    app = workflow.compile()
    
    return app


def run_research_pipeline(topic: str):
    """
    Run the complete research pipeline.
    
    Args:
        topic: The research topic to investigate
        
    Returns:
        dict: Final state containing search results, report, and PDF path
    """
    app = create_graph()
    
    # Initialize state
    initial_state = {
        "messages": [],
        "topic": topic,
        "search_results": "",
        "formatted_report": "",
        "pdf_path": ""
    }
    
    # Run the graph
    print(f"Starting research pipeline for topic: {topic}\n")
    print("=" * 60)
    
    final_state = None
    for step, state in enumerate(app.stream(initial_state), 1):
        node_name = list(state.keys())[0]
        print(f"\nStep {step}: {node_name.upper()}")
        print("-" * 60)
        
        if node_name == "searcher":
            print("Searching for information...")
        elif node_name == "writer":
            print("Formatting report...")
        elif node_name == "pdf_generator":
            print("Generating PDF...")
        
        final_state = state[node_name]
    
    print("\n" + "=" * 60)
    print("Pipeline completed successfully!")
    print(f"PDF saved to: {final_state['pdf_path']}")
    
    return final_state


if __name__ == "__main__":
    # Example usage
    topic = input("Enter a topic to research: ")
    result = run_research_pipeline(topic)
