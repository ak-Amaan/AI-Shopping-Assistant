import ollama
import json

def extract_structured_data(query, raw_data):

    prompt = f"""
You are a highly accurate product extraction AI.

Your task:
Extract product information from messy search results.

STRICT RULES:
- Return ONLY valid JSON
- DO NOT return None
- DO NOT explain anything
- If unsure, still return best guess from text

Each product must include:
- name
- price (if available)
- features (list of key specs)

Return at least 3 products if possible.

Example:
[
  {{
    "name": "Samsung 43 inch Smart TV",
    "price": "₹32000",
    "features": ["4K", "Smart TV", "HDR"]
  }}
]

TEXT:
{raw_data}
"""

    response = ollama.chat(
        model='llama3',
        messages=[{'role': 'user', 'content': prompt}]
    )

    content = response['message']['content']

    # 🔥 CLEAN RESPONSE (IMPORTANT)
    content = content.strip()

    # Remove accidental text before JSON
    if content.startswith("```"):
        content = content.split("```")[1]

    try:
        return json.loads(content)
    except:
        print("[Extractor ERROR] Raw Output:", content)
        return []