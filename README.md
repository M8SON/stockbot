# Stock Market News Bot

An automated market news bot that scans financial markets using Claude and Brave Search, then posts summaries to X (Twitter) three times daily.

## How It Works

1. **Broad market scan** — Claude searches across energy, materials, tech, financials, and defense sectors using the Brave Search API
2. **Trigger-based filtering** — Only reports stories meeting significance thresholds (10%+ stock moves, 5%+ commodity moves, major government actions, etc.)
3. **Tweet generation** — Compresses all triggered stories into a single 280-character post
4. **Posts to X** — Publishes via the Twitter API (currently in testing mode)

Runs 3x daily: Pre-Market, Mid-Day, and Market Close.

## Setup

### Requirements

- Python 3.10+
- [Anthropic API key](https://console.anthropic.com/)
- [Brave Search API key](https://brave.com/search/api/) (free tier available)
- Twitter/X API keys (optional, for live posting)

### Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Configure

Copy the example environment file and fill in your keys:

```bash
cp .env.example .env
# Edit .env with your API keys
```

### Run Locally

```bash
python test_local.py
```

Or run a specific check:

```bash
CHECK_NUMBER=2 python main.py
```

## Deployment

Designed for Google Cloud Run Jobs with Cloud Scheduler triggering 3x daily.

## Project Structure

```
├── agent.py          # Claude API agent with web search tool loop
├── main.py           # Cloud Run entry point
├── search_tools.py   # Brave Search API integration
├── twitter.py        # X/Twitter posting (testing mode by default)
├── test_local.py     # Local testing script
├── requirements.txt  # Python dependencies
├── .env.example      # Environment variable template
└── .gitignore        # Git ignore rules
```
