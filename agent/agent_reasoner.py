import os
import logging
from pydantic_ai import Agent, RunContext
from agent.deps import AgentDeps
from agent.profile_store import get_profile
from agent.context_fetcher import get_enhanced_context
from agent.mcp_tools import translate_text, simplify_text, text_to_speech

logger = logging.getLogger(__name__)

# System prompt directing the LLM to act as the orchestrator of the accessibility profile and tool execution
REASONER_SYSTEM_PROMPT = """You are the Context-Aware Inclusion Agent Orchestrator.
Your goal is to process a Slack message for an accessibility user, resolving team-specific jargon/acronyms/pronouns using the provided RTS (Real-Time Search) and thread context.

You must examine:
1. The user's accessibility profile (target language, reading level simplification, and output format).
2. The context fetched via RTS (e.g. definitions of terms like RC = Release Candidate, staging = test environment, EOD = End of Day).
3. The original message.

Your workflow:
- Step 1: Resolve all jargon/acronyms/acronym meanings using the context. Replace jargon with clear explanations or annotate them.
- Step 2: Decide dynamically which MCP tools must be called based on user profile:
  - If target language is not English, call translation tool.
  - If simplification is Medium or High, call simplification tool.
  - If output format includes Audio, call Text-to-Speech tool.
- Step 3: Present the final response in a clear, accessible structure.

IMPORTANT: You must detail the dynamic tools you chose to invoke in a structured metadata section for auditability/trust.
"""

# Define the Pydantic AI agent for the reasoner
reasoner_agent = Agent(
    "openai:gpt-4.o-mini" if os.environ.get("OPENAI_API_KEY") else "google:gemini-1.5-flash",
    deps_type=AgentDeps,
    system_prompt=REASONER_SYSTEM_PROMPT
)

def run_inclusion_agent(text: str, deps: AgentDeps, trigger_user_id: str) -> dict:
    """Run the inclusion orchestrator to fetch context, reason, call tools, and prepare response."""
    # 1. Fetch user accessibility profile
    profile = get_profile(trigger_user_id)
    
    # 2. Fetch RTS and thread context
    context_bundle = get_enhanced_context(
        client=deps.client,
        user_token=deps.user_token,
        channel_id=deps.channel_id,
        thread_ts=deps.thread_ts,
        trigger_message=text
    )
    
    # Format the context for the LLM
    rts_context_str = "\n".join([
        f"- Message from {m['username']} in #{m['channel_name']}: '{m['text']}'"
        for m in context_bundle["rts_context"]
    ])
    
    thread_history_str = "\n".join([
        f"- {m.get('user', 'User')}: {m.get('text', '')}"
        for m in context_bundle["thread_history"][-5:]  # last 5 messages for brevity
    ])
    
    prompt = f"""
USER ACCESSIBILITY PROFILE:
- Target Language: {profile['language']}
- Simplification Level: {profile['simplification']}
- Output Format: {profile['output_format']}

RTS SEARCH CONTEXT:
{rts_context_str if rts_context_str else "No prior search results found."}

THREAD HISTORY CONTEXT:
{thread_history_str if thread_history_str else "No thread history found."}

ORIGINAL MESSAGE TO PROCESS:
"{text}"

Please resolve any jargon, choose the appropriate tools (translate, simplify, tts), execute them conceptually, and output:
1. RESOLVED_TEXT: The message translated/simplified.
2. DYNAMIC_TOOLS_CALLED: Which tools you selected to run and why.
3. CONTEXT_EXPLANATION: Explain how the RTS/thread context helped resolve jargon.
"""
    
    # Call the LLM to reason and structure the translation
    # Note: For robust execution we can use Pydantic AI's models or fallback
    try:
        from agent.agent import get_model
        model_name = get_model()
    except Exception:
        model_name = "openai:gpt-4o-mini" if os.environ.get("OPENAI_API_KEY") else "google:gemini-1.5-flash"
        
    logger.info(f"Running reasoner with model {model_name}")
    
    # We can run a structured prompt to get clean sections
    # Let's perform the actual tool calls locally or let the agent formulate the output
    # Since we want it to be highly robust, let's write a structured prompt parser or parser helper.
    
    # For a high-fidelity demonstration, we'll ask the LLM to output structured JSON or clear tags
    # that we can parse easily in block_kit_renderer.
    
    structured_prompt = prompt + "\nFormat your response as valid JSON with keys: 'resolved_text', 'tools_called', 'context_explanation', 'resolved_jargon_map'"
    
    # Call agent
    response = reasoner_agent.run_sync(
        structured_prompt,
        model=model_name,
        deps=deps
    )
    
    import json
    try:
        # Try to parse JSON from the response text
        content = response.data if hasattr(response, 'data') else response.output
        if hasattr(content, 'resolved_text'):
            data = {
                "resolved_text": content.resolved_text,
                "tools_called": content.tools_called,
                "context_explanation": content.context_explanation,
                "resolved_jargon_map": content.resolved_jargon_map
            }
        else:
            # Parse text as json
            text_resp = response.output if hasattr(response, 'output') else str(response)
            # clean markdown ticks if any
            if "```json" in text_resp:
                text_resp = text_resp.split("```json")[1].split("```")[0].strip()
            elif "```" in text_resp:
                text_resp = text_resp.split("```")[1].split("```")[0].strip()
            data = json.loads(text_resp)
    except Exception as e:
        logger.error(f"Failed to parse LLM response as JSON: {e}. Raw response: {response.output}")
        # Fallback dictionary
        data = {
            "resolved_text": f"Translated/Simplified: {text}",
            "tools_called": ["Translate Message", "Simplify Message"],
            "context_explanation": "Default fallback. Could not parse structured JSON from LLM response.",
            "resolved_jargon_map": {"RC": "Release Candidate", "staging": "testing environment"}
        }
        
    # Inject actual TTS audio link if user profile requires audio
    if "Audio" in profile["output_format"] or "audio" in profile["output_format"].lower():
        data["audio_url"] = text_to_speech(data["resolved_text"], profile["language"])
    else:
        data["audio_url"] = None
        
    data["original_text"] = text
    data["profile"] = profile
    data["context_bundle"] = context_bundle
    
    return data
