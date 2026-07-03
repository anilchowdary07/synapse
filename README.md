# Synapse: Context-Aware Inclusion Agent

An intelligent, accessibility-focused Slack Agent built using the Slack Bolt Framework, Pydantic AI, Gemini, and the Model Context Protocol (MCP). 

Built for the **Slack Agent Builder Challenge** under the **Slack Agent for Good** track.

## Core Features
1. **Context-Aware Translations & Simplification:** Translates and simplifies workspace messages based on user profiles while using live search context to resolve team-specific jargon/acronyms (e.g. `RC`, `staging`, `EOD`).
2. **Dynamic MCP Tool Selection:** Automatically determines whether to apply translation, cognitive simplification, or text-to-speech (TTS) voice synthesis based on user settings.
3. **Auditability & Trust Layout:** Posts response cards in Block Kit showing a collapsible section with the exact search context used to resolve acronyms.
4. **Onboarding Settings:** Interactive modal configured with `/synapse-settings` to configure user preferences.
5. **Thread Catch-Up:** `/catch-me-up` slash command for a quick, permission-scoped summary of missed threads in the user's target language.

---

## Required Slack Scopes

### Bot Scopes
- `app_mentions:read` — Listen to mentions.
- `chat:write` — Post cards.
- `commands` — Register slash commands.
- `im:write` — Send direct settings confirmations.

### User Scopes (RTS Context Fetching)
- `search:read` — Search messages/files across public and private channels the user has access to.
- `search:read.public` — Read public search results.
- `search:read.private` — Read private search results (permission-scoped boundary).

---

## Technical Stack & Wiring

### 1. RTS (Real-Time Search) API Integration
In `agent/context_fetcher.py`, the agent extracts jargon or capitalized acronyms from incoming messages and queries the `search.messages` API. Crucially, the search uses the requesting user's OAuth user token (`xoxp-`), ensuring results are strictly scoped to the channels and files the user actually has permission to view.

### 2. MCP Server Configuration
The app leverages the **Slack MCP Server** stream capabilities. The agent reasoner determines which tool execution paths to take, invoking modular functions in `agent/mcp_tools.py` that model separate translation, simplification, and speech microservices.

---

## Installation & Setup

### 1. Prerequisites
- Python 3.10+
- Slack CLI installed (`brew install --cask slack-cli`)

### 2. Clone and Setup Environment
Copy `.env.sample` to `.env` and configure your API keys:
```bash
cp .env.sample .env
```
Ensure you set your `GEMINI_API_KEY`, `OPENAI_API_KEY`, or `ANTHROPIC_API_KEY`.

### 3. Install Dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Run the Agent
Use the Slack CLI to sync your manifest and launch the app in Socket Mode:
```bash
slack run
```

### 5. Post Seed Demo Data
To test the RTS context resolving acronyms, run the seed script to publish definition messages to a public channel:
```bash
python seed_demo_data.py
```
Then, try mentioning the bot with a message containing acronyms:
> `@synapse Can you explain: please deploy the RC to staging before EOD`
