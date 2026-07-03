# Synapse: Context-Aware Inclusion Agent Architecture

The Synapse agent is designed to translate, simplify, and synthesize messages on Slack for non-native English speakers or hard-of-hearing team members. Unlike generic translation tools, it queries the workspace context via Slack's Search API to resolve team-specific jargon and acronyms.

Below is the modular architecture of the project:

```mermaid
graph TD
    User([Slack User]) -->|Message / Slash Command| Bolt[Slack Bolt App.py]
    Bolt -->|1. Trigger Event| Fetcher[context_fetcher.py]
    Fetcher -->|RTS API Query| SlackSearch[(Slack RTS / Search API)]
    SlackSearch -->|Permission-Scoped Context| Fetcher
    Fetcher -->|Thread & RTS Context Bundle| Reasoner[agent_reasoner.py]
    
    Reasoner -->|2. Dynamic Decision| MCP[mcp_tools.py]
    MCP -->|Translate Text| LLM[Gemini / LLM]
    MCP -->|Simplify Content| LLM
    MCP -->|Generate TTS Audio| TTS[gTTS Synthesis]
    
    MCP -->|Resolved Elements| Reasoner
    Reasoner -->|3. Compile Payload| Renderer[block_kit_renderer.py]
    Renderer -->|4. Build Blocks| Bolt
    Bolt -->|Interactive Card| User
```

## Core Modules

### 1. Presentation & Routing Layer (`app.py` & `listeners/`)
- Built using **Slack Bolt for Python**.
- Handlers listen for `@mentions`, direct messages, slash commands (`/synapse-settings`, `/catch-me-up`), and settings modal submissions.
- Manages user onboarding and profile persistence (stored in `agent/profile_store.py`).

### 2. RTS Context-Fetch Layer (`agent/context_fetcher.py`)
- Analyzes incoming messages for acronyms (e.g. `RC`, `EOD`) or jargon.
- Queries Slack's **Real-Time Search (RTS) API** (`search.messages`) with the user's permission scopes.
- Fetches thread histories using `conversations.replies` to ensure threads stay in context.

### 3. LLM Reasoning & Tool Orchestration Layer (`agent/agent_reasoner.py`)
- Powered by **Pydantic AI** and **Gemini**.
- Dynamically selects which accessibility tools (from `mcp_tools.py`) to run based on the recipient's configured accessibility profile.
- Feeds the resolved acronym meanings (RTS results) to the LLM so translations and simplifications are context-accurate.

### 4. Accessibility Toolset / MCP Layer (`agent/mcp_tools.py`)
- Simulates an MCP-hosted environment of services.
- Exposes tools to translate text, simplify reading levels, and synthesize text-to-speech (TTS) audio.

### 5. Block Kit UI Renderer (`agent/block_kit_renderer.py`)
- Compiles the final payload into a rich Slack Block Kit card.
- Displays:
  - Translated/simplified message.
  - Interactive "Listen to Audio" button (if TTS chosen).
  - Collapsible audit section: "How RTS Context Resolved Jargon" showing references.
  - Recipient profile settings summary.
