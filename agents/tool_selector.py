import ollama
from utils.category import detect_category


def tool_selector_agent(query):
    query_lower = query.lower()
    category = detect_category(query)

    # ✅ Category-based routing
    if category in ["laptop", "mobile", "tv"]:
        return "web_search"

    # ✅ Intent fallback
    if any(word in query_lower for word in ["buy", "price", "under"]):
        return "web_search"

    return "general"


def tool_selector_agent(query):
    prompt = f"""
You are a tool selection agent.

Decide which tool to use based on the user query.

Available tools:
1. phone_data → for phone-related queries
2. web_search → for all other queries needing real-time info
3. general → for basic reasoning

User Query: {query}

Output ONLY one word:
phone_data OR web_search OR general
"""

    response = ollama.chat(
        model='llama3',
        messages=[{'role': 'user', 'content': prompt}]
    )

    return response['message']['content'].strip().lower()