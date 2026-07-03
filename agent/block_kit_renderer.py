def render_inclusion_card(data: dict) -> list:
    """Renders the translated/simplified message and RTS context metadata as a beautiful Block Kit message."""
    resolved_text = data.get("resolved_text", "")
    original_text = data.get("original_text", "")
    tools_called = data.get("tools_called", [])
    context_explanation = data.get("context_explanation", "")
    resolved_jargon_map = data.get("resolved_jargon_map", {})
    audio_url = data.get("audio_url")
    profile = data.get("profile", {})
    
    # Formulate tools description
    tools_str = ", ".join([f"`{t}`" for t in tools_called]) if tools_called else "None"
    
    # Formulate jargon map description
    jargon_str = ""
    if resolved_jargon_map:
        jargon_str = "\n".join([f"• *{k}* → {v}" for k, v in resolved_jargon_map.items()])
    
    blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": "✨ Synapse Context-Aware Translation",
                "emoji": True
            }
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*{resolved_text}*"
            }
        }
    ]
    
    # Add Audio Player section if audio is generated
    if audio_url:
        blocks.append({
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "text": "🔊 Listen to Audio Translation",
                        "emoji": True
                    },
                    "url": audio_url,
                    "action_id": "listen_audio_btn"
                }
            ]
        })
        
    blocks.append({"type": "divider"})
    
    # Context Used and Profile info
    blocks.append({
        "type": "context",
        "elements": [
            {
                "type": "mrkdwn",
                "text": f"👤 *Recipient Profile:* Lang: `{profile.get('language')}` | Simplify: `{profile.get('simplification')}` | Format: `{profile.get('output_format')}`"
            },
            {
                "type": "mrkdwn",
                "text": f"⚙️ *MCP Tools Dynamically Selected:* {tools_str}"
            }
        ]
    })
    
    # Collapsible-like section showing context details
    blocks.append({
        "type": "section",
        "text": {
            "type": "mrkdwn",
            "text": f"🔍 *How RTS Context Resolved Jargon:*\n{context_explanation}"
        }
    })
    
    if jargon_str:
        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*Resolved Terms:*\n{jargon_str}"
            }
        })
        
    # Original message comparison for auditability/trust
    blocks.append({
        "type": "context",
        "elements": [
            {
                "type": "mrkdwn",
                "text": f"📖 *Original text:* \"{original_text}\""
            }
        ]
    })
    
    return blocks

def render_settings_modal(user_id: str, profile: dict) -> dict:
    """Builds the interactive onboarding and settings modal for accessibility profiles."""
    current_lang = profile.get("language", "Spanish")
    current_simplify = profile.get("simplification", "Medium")
    current_format = profile.get("output_format", "Text + Audio")
    
    languages = ["Spanish", "French", "Japanese", "German", "ASL Gloss", "Simple English"]
    simplification_options = ["None", "Medium", "High"]
    format_options = ["Text Only", "Text + Audio"]
    
    modal = {
        "type": "modal",
        "callback_id": "synapse_settings_modal",
        "title": {
            "type": "plain_text",
            "text": "Accessibility Settings"
        },
        "submit": {
            "type": "plain_text",
            "text": "Save Settings"
        },
        "close": {
            "type": "plain_text",
            "text": "Cancel"
        },
        "blocks": [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "Customize your inclusion settings so the agent can tailor translations, simplification, and speech output to your needs."
                }
            },
            {
                "type": "input",
                "block_id": "language_block",
                "element": {
                    "type": "static_select",
                    "placeholder": {
                        "type": "plain_text",
                        "text": "Select target language"
                    },
                    "options": [
                        {
                            "text": {"type": "plain_text", "text": lang},
                            "value": lang
                        } for lang in languages
                    ],
                    "initial_option": {
                        "text": {"type": "plain_text", "text": current_lang},
                        "value": current_lang
                    },
                    "action_id": "language_select"
                },
                "label": {
                    "type": "plain_text",
                    "text": "Target Language"
                }
            },
            {
                "type": "input",
                "block_id": "simplification_block",
                "element": {
                    "type": "radio_buttons",
                    "options": [
                        {
                            "text": {"type": "plain_text", "text": opt},
                            "value": opt
                        } for opt in simplification_options
                    ],
                    "initial_option": {
                        "text": {"type": "plain_text", "text": current_simplify},
                        "value": current_simplify
                    },
                    "action_id": "simplification_radio"
                },
                "label": {
                    "type": "plain_text",
                    "text": "Reading Level / Cognitive Simplification"
                }
            },
            {
                "type": "input",
                "block_id": "format_block",
                "element": {
                    "type": "radio_buttons",
                    "options": [
                        {
                            "text": {"type": "plain_text", "text": opt},
                            "value": opt
                        } for opt in format_options
                    ],
                    "initial_option": {
                        "text": {"type": "plain_text", "text": current_format},
                        "value": current_format
                    },
                    "action_id": "format_radio"
                },
                "label": {
                    "type": "plain_text",
                    "text": "Output Format"
                }
            }
        ]
    }
    return modal
