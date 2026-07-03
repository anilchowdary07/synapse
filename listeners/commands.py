import logging
from slack_bolt import App, Ack, Say
from slack_sdk import WebClient
from agent.profile_store import get_profile, set_profile
from agent.block_kit_renderer import render_settings_modal
from agent.agent_reasoner import run_inclusion_agent
from agent.deps import AgentDeps

logger = logging.getLogger(__name__)

def register_commands(app: App):
    
    @app.command("/synapse-settings")
    def handle_inclusion_settings(ack: Ack, body: dict, client: WebClient):
        ack()
        user_id = body.get("user_id")
        trigger_id = body.get("trigger_id")
        
        # Get current profile or defaults
        profile = get_profile(user_id)
        
        # Build and open the modal
        modal = render_settings_modal(user_id, profile)
        try:
            client.views_open(
                trigger_id=trigger_id,
                view=modal
            )
        except Exception as e:
            logger.error(f"Error opening settings modal: {e}")

    @app.command("/catch-me-up")
    def handle_catch_me_up(ack: Ack, body: dict, client: WebClient, say: Say, context):
        ack()
        user_id = body.get("user_id")
        channel_id = body.get("channel_id")
        thread_ts = body.get("thread_ts")
        
        # If thread_ts is not present, use the channel's latest messages
        # RTS context-fetcher can pull recent context in this channel
        
        # We can trigger the reasoner with a request to summarize the thread/channel
        prompt_text = "Summarize the key decisions, action items, and ongoing discussions here."
        
        # Create deps
        deps = AgentDeps(
            client=client,
            user_id=user_id,
            channel_id=channel_id,
            thread_ts=thread_ts or "",
            message_ts="",
            user_token=context.user_token,
        )
        
        # Inform the user we are working on it
        client.chat_postEphemeral(
            channel=channel_id,
            user=user_id,
            text="⏳ Gathering live permission-scoped context and generating your summary..."
        )
        
        try:
            from agent.block_kit_renderer import render_inclusion_card
            inclusion_data = run_inclusion_agent(prompt_text, deps, user_id)
            blocks = render_inclusion_card(inclusion_data)
            
            # Post the response ephemerally so only the user requesting it sees the translation (great for inclusion/privacy!)
            client.chat_postEphemeral(
                channel=channel_id,
                user=user_id,
                blocks=blocks
            )
        except Exception as e:
            logger.error(f"Error running /catch-me-up: {e}")
            client.chat_postEphemeral(
                channel=channel_id,
                user=user_id,
                text=f"⚠️ Failed to catch you up: {e}"
            )

    # Register view submission for modal settings save
    @app.view("synapse_settings_modal")
    def handle_settings_save(ack: Ack, body: dict, client: WebClient):
         ack()
         user_id = body.get("user", {}).get("id")
         view_state = body.get("view", {}).get("state", {}).get("values", {})
         
         # Parse states
         try:
             language = view_state["language_block"]["language_select"]["selected_option"]["value"]
             simplification = view_state["simplification_block"]["simplification_radio"]["selected_option"]["value"]
             format_val = view_state["format_block"]["format_radio"]["selected_option"]["value"]
             
             # Save settings
             set_profile(user_id, language, simplification, format_val)
             
             # Send DM confirming settings saved
             client.chat_postMessage(
                 channel=user_id,
                 text=f"✅ *Synapse Settings Saved!*\n• Target Language: `{language}`\n• Simplification: `{simplification}`\n• Output Format: `{format_val}`"
             )
         except Exception as e:
             logger.error(f"Error saving settings view: {e}")
