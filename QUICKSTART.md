# Quick Start Guide

Get up and running with the LangGraph Research Pipeline in 5 minutes!

## Prerequisites

- Python 3.9 or higher
- pip package manager
- Tavily API key ([sign up here](https://tavily.com))
- Anthropic API key ([sign up here](https://console.anthropic.com))

## Installation Steps

### 1. Navigate to Project Directory

```bash
cd langgraph-research-pdf
```

### 2. Create Virtual Environment (Recommended)

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up API Keys

Create a `.env` file in the project directory:

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```
TAVILY_API_KEY=tvly-xxxxxxxxxxxxxxxxxx
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

**Getting API Keys:**

- **Tavily**: Visit https://tavily.com → Sign up → Copy API key from dashboard
- **Anthropic**: Visit https://console.anthropic.com → Create account → Generate API key

### 5. Verify Installation

Run the test suite:

```bash
python test_pipeline.py
```

Expected output:
```
✓ Tavily API key found
✓ Anthropic API key found
✓ Searcher agent created with 1 tool(s)
✓ Writer agent created
✓ PDF agent created
...
Total: 5/5 tests passed
🎉 All tests passed! The pipeline is ready to use.
```

## First Research

### Option 1: Interactive Mode

```bash
python agent_graph.py
```

You'll be prompted to enter a topic:
```
Enter a topic to research: The impact of AI on healthcare
```

### Option 2: Example Scripts

```bash
python examples.py
```

Choose from 6 different examples demonstrating various use cases.

### Option 3: Programmatic Usage

Create a new Python file:

```python
from agent_graph import run_research_pipeline

# Research a topic
result = run_research_pipeline("Quantum Computing Applications")

# Access results
print(f"PDF saved to: {result['pdf_path']}")
```

## What Happens?

1. **Searcher Agent** searches Tavily for information
2. **Writer Agent** formats findings into a structured report
3. **PDF Generator** creates a professional PDF document

Total time: 30-60 seconds depending on topic complexity

## Output

Your PDF will be saved in the current directory with a filename like:
```
The_impact_of_AI_on_healthcare_report.pdf
```

## Troubleshooting

### "API key not found"
- Check that `.env` file exists in the project directory
- Verify keys are properly set without quotes or extra spaces
- Ensure `.env` is not `.env.example`

### "Module not found"
```bash
pip install -r requirements.txt --upgrade
```

### "Permission denied" when creating PDF
- Ensure write permissions in current directory
- Try running from a different directory

### Search returns no results
- Check Tavily API key validity
- Verify internet connection
- Check API quota hasn't been exceeded

## Next Steps

- Read the full [README.md](README.md) for advanced features
- Run `python visualize.py` to see the workflow structure
- Explore `config.py` to customize agent behavior
- Check `examples.py` for different use cases

## Quick Reference

| Command | Purpose |
|---------|---------|
| `python agent_graph.py` | Run interactive mode |
| `python examples.py` | Run example scenarios |
| `python test_pipeline.py` | Verify installation |
| `python visualize.py` | Show workflow structure |

## Common Topics to Try

- "The future of renewable energy"
- "Impact of quantum computing on cryptography"
- "Recent developments in gene editing"
- "Climate change mitigation strategies"
- "Artificial intelligence in education"

## Getting Help

1. Check the troubleshooting section above
2. Review the full [README.md](README.md)
3. Verify API keys are valid and have credits
4. Run tests: `python test_pipeline.py`

## Project Structure

```
langgraph-research-pdf/
├── agent_graph.py       # Main pipeline implementation
├── config.py           # Configuration settings
├── examples.py         # Example usage scripts
├── test_pipeline.py    # Test suite
├── visualize.py        # Workflow visualization
├── requirements.txt    # Dependencies
├── .env               # Your API keys (create this)
└── README.md          # Full documentation
```

---

**Happy researching! 🚀**

For detailed documentation, see [README.md](README.md)
