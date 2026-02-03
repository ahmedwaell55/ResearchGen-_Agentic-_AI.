# LangGraph Research to PDF Pipeline

A multi-agent system built with LangGraph that automatically researches topics, formats findings into professional reports, and generates PDF documents.

## Overview

This project demonstrates an agentic AI workflow using LangGraph with three specialized agents:

1. **Searcher Agent** - Uses Tavily Search API to research topics
2. **Writer Agent** - Formats research findings into professional reports  
3. **PDF Generator Agent** - Creates polished PDF documents

## Architecture

```
┌─────────────┐
│   Input     │
│   Topic     │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│  SEARCHER AGENT                 │
│  - Uses Tavily Search tool      │
│  - Gathers comprehensive info   │
│  - Multiple search queries      │
└──────┬──────────────────────────┘
       │
       │ search_results
       ▼
┌─────────────────────────────────┐
│  WRITER AGENT                   │
│  - Formats into report          │
│  - Structures content           │
│  - Polishes language            │
└──────┬──────────────────────────┘
       │
       │ formatted_report
       ▼
┌─────────────────────────────────┐
│  PDF GENERATOR AGENT            │
│  - Creates PDF document         │
│  - Professional layout          │
│  - Proper formatting            │
└──────┬──────────────────────────┘
       │
       ▼
┌─────────────┐
│  PDF File   │
└─────────────┘
```

## Features

- **Intelligent Search**: Uses Tavily's advanced search with multiple queries
- **Tool Binding**: Proper LangChain tool integration with the LLM
- **Agent Specialization**: Each agent has a focused system prompt for its task
- **State Management**: LangGraph state flows through all agents
- **Professional PDFs**: ReportLab-based PDF generation with proper formatting
- **Markdown Support**: Writer agent uses markdown, PDF generator parses it

## Installation

### Prerequisites

- Python 3.9+
- Tavily API key ([Get one here](https://tavily.com))
- Groq API key ([Get one here](https://console.groq.com))

### Setup

1. Clone or download this project:
```bash
cd langgraph-research-pdf
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file with your API keys:
```bash
cp .env.example .env
# Edit .env and add your API keys
```

Your `.env` file should look like:
```
TAVILY_API_KEY=tvly-xxxxxxxxxxxxx
Groq_API_key=sk-ant-xxxxxxxxxxxxx
```

## Usage

### Basic Usage

Run the script and enter a topic when prompted:

```bash
python agent_graph.py
```

Example:
```
Enter a topic to research: The impact of quantum computing on cryptography

Starting research pipeline for topic: The impact of quantum computing on cryptography

============================================================

Step 1: SEARCHER
------------------------------------------------------------
Searching for information...

Step 2: WRITER
------------------------------------------------------------
Formatting report...

Step 3: PDF_GENERATOR
------------------------------------------------------------
Generating PDF...

============================================================
Pipeline completed successfully!
PDF saved to: /path/to/The_impact_of_quantum_computing_on_cryptography_report.pdf
```

### Programmatic Usage

```python
from agent_graph import run_research_pipeline

# Run the pipeline
result = run_research_pipeline("Artificial Intelligence in Healthcare")

# Access results
print(f"Search results: {result['search_results']}")
print(f"Formatted report: {result['formatted_report']}")
print(f"PDF location: {result['pdf_path']}")
```

## Project Structure

```
langgraph-research-pdf/
│
├── agent_graph.py          # Main application with agent graph
├── requirements.txt        # Python dependencies
├── .env.example           # Example environment variables
├── .env                   # Your API keys (create this)
└── README.md             # This file
```

## Agent Details

### Searcher Agent

**System Prompt:**
- Focuses on finding accurate, comprehensive information
- Performs multiple searches for thorough coverage
- Summarizes findings clearly

**Tools:**
- `TavilySearchResults`: Configured with advanced search depth, up to 5 results per query

**Tool Binding:**
```python
agent = llm.bind_tools([tavily_tool])
```

### Writer Agent

**System Prompt:**
- Transforms raw research into polished reports
- Organizes with clear sections and headings
- Maintains professional, engaging tone

**Output Format:**
- Title
- Executive Summary
- Main sections with subsections
- Key findings
- Conclusion
- References

### PDF Generator Agent

**Implementation:**
- Uses ReportLab for professional PDF creation
- Parses markdown formatting
- Handles headings, paragraphs, lists, and bold text
- Proper spacing and layout

## LangGraph Features Used

### State Definition
```python
class ResearchState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    topic: str
    search_results: str
    formatted_report: str
    pdf_path: str
```

### Graph Construction
```python
workflow = StateGraph(ResearchState)
workflow.add_node("searcher", searcher_node)
workflow.add_node("writer", writer_node)
workflow.add_node("pdf_generator", pdf_generator_node)
workflow.add_edge("searcher", "writer")
workflow.add_edge("writer", "pdf_generator")
```

### Tool Integration
- Tools are bound to LLMs using `llm.bind_tools()`
- ToolNode handles tool execution
- Results flow back to the agent for final response

## Customization

### Modify Search Depth
In `create_searcher_agent()`:
```python
tavily_tool = TavilySearchResults(
    max_results=10,  # Increase for more results
    search_depth="advanced",  # or "basic"
)
```

### Change Writing Style
Modify `WRITER_PROMPT` to adjust tone, structure, or format.

### Customize PDF Layout
Edit `pdf_generator_node()` to change:
- Page size: `pagesize=letter` → `pagesize=A4`
- Margins: `rightMargin=72`
- Font styles: Modify styles dictionary
- Formatting logic: Update markdown parsing

### Use Different LLM Models
```python
llm = ChatAnthropic(
    model="llama-3.1-8b-instant",  # Use Opus for higher quality
    temperature=0.5,
)
```

## Troubleshooting

### API Key Issues
- Ensure `.env` file is in the same directory as `agent_graph.py`
- Check that keys are valid and have sufficient credits
- Verify keys don't have extra spaces or quotes

### Import Errors
```bash
pip install -r requirements.txt --upgrade
```

### PDF Generation Errors
- Ensure you have write permissions in the current directory
- Check that topic names don't contain invalid filename characters

### Tavily Search Errors
- Verify API key is active
- Check network connectivity
- Ensure search quota hasn't been exceeded

## Advanced Features

### Adding Conditional Logic
LangGraph supports conditional edges:

```python
def should_continue(state):
    if len(state['search_results']) < 100:
        return "searcher"  # Search again
    return "writer"

workflow.add_conditional_edges(
    "searcher",
    should_continue,
    {"searcher": "searcher", "writer": "writer"}
)
```

### Human-in-the-Loop
Add review steps:

```python
def human_review_node(state):
    print(f"Report preview:\n{state['formatted_report'][:500]}...")
    approval = input("Approve? (y/n): ")
    if approval.lower() != 'y':
        state['formatted_report'] = input("Enter revised report: ")
    return state

workflow.add_node("review", human_review_node)
workflow.add_edge("writer", "review")
workflow.add_edge("review", "pdf_generator")
```

### Adding More Agents
Extend with new agents:

```python
# Fact-checker agent
def fact_checker_node(state):
    agent = create_fact_checker_agent()
    # Verify claims in search_results
    return state

workflow.add_node("fact_checker", fact_checker_node)
workflow.add_edge("searcher", "fact_checker")
workflow.add_edge("fact_checker", "writer")
```

## Best Practices

1. **System Prompts**: Be specific about agent roles and expectations
2. **Tool Docstrings**: Write clear descriptions for better tool selection
3. **State Management**: Keep state clean and well-typed
4. **Error Handling**: Add try-catch blocks for production use
5. **Logging**: Implement proper logging for debugging
6. **Testing**: Test each agent independently before integration

## License

MIT License - feel free to use and modify for your projects.

## Contributing

Contributions are welcome! Areas for improvement:
- Additional output formats (HTML, DOCX)
- More sophisticated PDF layouts
- Citation management
- Multi-language support
- Agent performance metrics

## Resources

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Tavily API Docs](https://docs.tavily.com/)
- [Groq Documentation](https://console.groq.com/docs)
- [ReportLab User Guide](https://www.reportlab.com/docs/reportlab-userguide.pdf)

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review LangGraph and LangChain documentation
3. Verify API key validity and quotas
4. Check that all dependencies are installed correctly
