import logging
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

logger = logging.getLogger(__name__)

def fetch_thread_context(client: WebClient, channel_id: str, thread_ts: str) -> list:
    """Fetch all replies in the current thread to understand history/context."""
    try:
        response = client.conversations_replies(
            channel=channel_id,
            ts=thread_ts,
            limit=50
        )
        messages = response.get("messages", [])
        return messages
    except SlackApiError as e:
        logger.error(f"Error fetching thread replies: {e}")
        return []

def search_live_context(client: WebClient, user_token: str, query: str, channel_id: str = None) -> list:
    """Use RTS (Search API) with user's token to pull permission-scoped context."""
    if not user_token:
        logger.warning("No user token provided for Search API. Skipping search.")
        return []
    
    # Create client using user token to respect user permission boundaries (permission-scoping)
    user_client = WebClient(token=user_token)
    
    try:
        # Search for messages. Limit search query to target channel if channel_id is provided
        search_query = query
        if channel_id:
            # Filter search within the current channel for relevance
            search_query = f"{query} in:{channel_id}"
            
        logger.info(f"RTS query: '{search_query}'")
        response = user_client.search_messages(
            query=search_query,
            count=5
        )
        
        matches = response.get("messages", {}).get("matches", [])
        results = []
        for match in matches:
            results.append({
                "channel_name": match.get("channel", {}).get("name"),
                "username": match.get("username"),
                "text": match.get("text"),
                "permalink": match.get("permalink"),
                "ts": match.get("ts")
            })
        return results
    except SlackApiError as e:
        logger.error(f"RTS search failure: {e}")
        # Fall back to general search without channel filter
        try:
            response = user_client.search_messages(query=query, count=3)
            return response.get("messages", {}).get("matches", [])
        except Exception:
            return []

def extract_acronyms_and_jargon(text: str) -> list:
    """Extract potential acronyms or jargon from message to query RTS API."""
    import re
    # Capitalized words of length 2-5 (e.g. RC, EOD, PR, API, CI)
    acronyms = re.findall(r'\b[A-Z]{2,5}\b', text)
    # Also look for common tech/team jargon terms (lowercase or capitalized)
    jargon_keywords = ["staging", "prod", "main", "trunk", "sprint", "blocker", "deploy"]
    words = text.lower().split()
    found_jargon = [term for term in jargon_keywords if term in words]
    
    # Combine unique search terms
    search_terms = list(set(acronyms + found_jargon))
    return search_terms

def get_enhanced_context(client: WebClient, user_token: str, channel_id: str, thread_ts: str, trigger_message: str) -> dict:
    """Combines thread history and RTS search results to provide a comprehensive context bundle."""
    thread_history = fetch_thread_context(client, channel_id, thread_ts)
    
    # Extract search terms from the triggering message
    search_terms = extract_acronyms_and_jargon(trigger_message)
    
    rts_results = []
    if user_token and search_terms:
        # Query RTS for the most unique jargon word or join them
        query_str = " OR ".join(search_terms)
        rts_results = search_live_context(client, user_token, query_str, channel_id)
        
    return {
        "thread_history": thread_history,
        "search_terms_queried": search_terms,
        "rts_context": rts_results
    }
