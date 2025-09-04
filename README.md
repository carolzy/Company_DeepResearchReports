# Company Deep Research Reports

AI-powered research agent for generating comprehensive company profiles with LinkedIn integration.

## Overview

This research agent automatically generates detailed company reports including:
- Company overview and founding details
- **LinkedIn profiles** of founders/CEOs and VPs of Engineering
- Product features and capabilities
- Funding information and investors
- Customer analysis and use cases
- Competitive landscape
- Proper source attribution

## Features

- **LinkedIn Integration**: Automatically finds and extracts LinkedIn profiles of key executives
- **Batch Processing**: Research multiple companies automatically
- **Comprehensive Reports**: Detailed markdown reports with proper formatting
- **Source References**: All information linked to original sources
- **URL Support**: Accepts both company names and URLs

## Setup

1. **Install Dependencies**:
```bash
pip install dspy-ai exa_py python-dotenv
```

2. **Configure API Keys**:
Create a `.env` file with:
```bash
# Gemini API key (for language model)
LM_API_KEY=your_gemini_api_key
LM_MODEL_NAME=gemini/gemini-2.0-flash

# Exa API key (for search and crawl)
EXA_API_KEY=your_exa_api_key
```

## Usage

### Single Company Research
```bash
python3 research_agent.py "Company Name or URL" --auto
```

### Batch Research
```bash
python3 batch_research.py
```

Edit the `companies` list in `batch_research.py` to add your target companies.

## Output

Reports are saved as markdown files in the `research_results/` directory with:
- Comprehensive company analysis
- LinkedIn profiles prominently displayed
- Proper source attribution
- Professional formatting

### LinkedIn Files

After batch research completion, two LinkedIn files are automatically generated:

#### Founder_LinkedIn.md
- **Simple list of founder/CEO LinkedIn profiles**
- Clean format for basic outreach
- Quick reference section with all URLs

#### Important_clues.md
- **Most recent LinkedIn posts** from founders/CEOs and VPs of Engineering
- **Perfect timing clues** for outreach - engage when they're active!
- Direct links to recent posts with context
- **💡 Outreach tips** for each company

Perfect for sales outreach and lead generation with optimal timing!

## API Keys Required

- **Gemini API**: Get from [Google AI Studio](https://makersuite.google.com/app/apikey)
- **Exa API**: Get from [exa.ai](https://exa.ai/)

## Example Output

Each report includes:
- Company Overview
- **LinkedIn Profiles** (Founders, CEO, VP of Engineering)
- Product Details
- Funding History
- Customer Analysis
- Competitive Landscape
- Information Table
- Source References

Perfect for sales research, competitive analysis, and lead generation!
