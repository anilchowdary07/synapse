import os
import sys
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from dotenv import load_dotenv

load_dotenv()

def seed_data():
    token = os.environ.get("SLACK_BOT_TOKEN") or os.environ.get("SLACK_USER_TOKEN")
    if not token:
        print("Error: Please set SLACK_BOT_TOKEN or SLACK_USER_TOKEN in your environment or .env file.")
        sys.exit(1)
        
    client = WebClient(token=token)
    
    # We will try to find a general channel or a test channel to post the seed context.
    try:
        channels_res = client.conversations_list(types="public_channel", limit=20)
        channels = channels_res.get("channels", [])
        if not channels:
            print("No public channels found. Make sure the bot is added to the workspace.")
            sys.exit(1)
            
        # Target the first channel, usually #general or similar, or prompt/look for a test channel
        target_channel = None
        for chan in channels:
            if chan.get("name") in ["general", "random", "test", "development"]:
                target_channel = chan.get("id")
                target_name = chan.get("name")
                break
        if not target_channel:
            target_channel = channels[0].get("id")
            target_name = channels[0].get("name")
            
        print(f"Targeting channel: #{target_name} ({target_channel})")
        
        # Post context messages explaining acronyms
        context_messages = [
            "📢 *Team Glossary Announcement:* For all upcoming deliverables, *RC* refers to the *Release Candidate* build, and *staging* is our pre-production test cluster on AWS.",
            "⏰ *Schedule Update:* Reminder that *EOD* stands for *End of Day* which is *5:00 PM Eastern Standard Time* for this team.",
            "🔧 *Deployment Protocol:* Always make sure the *PR* (Pull Request) is approved by at least two senior engineers before merging to the main branch."
        ]
        
        print("Posting glossary/context definitions to channel...")
        for msg in context_messages:
            res = client.chat_postMessage(channel=target_channel, text=msg)
            print(f"Posted message: {res.get('ts')}")
            
        print("\n✅ Seed data successfully posted! The inclusion agent will now be able to search and resolve 'RC', 'staging', 'EOD', and 'PR' using Slack's Real-Time Search API.")
        
    except SlackApiError as e:
        print(f"Slack API Error: {e.response.get('error')}")
        print("Make sure your token is correct and the bot has permissions (chat:write, channels:read).")

if __name__ == "__main__":
    seed_data()
