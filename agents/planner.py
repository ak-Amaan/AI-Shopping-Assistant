import ollama

def planner_agent(query, context):
    prompt = f"""
User Query: {query}

Past Context:
{context}

Break this into:
- Goal
- Factors
- Required Data
"""

    response = ollama.chat(
        model='llama3',
        messages=[{'role': 'user', 'content': prompt}]
    )

    return response['message']['content']