import re
import difflib

COMMON_WORDS = [
    "buy", "best", "under", "laptop", "mobile", "phone",
    "price", "specs", "for", "gaming", "student"
]


def smart_fallback(query):
    words = query.split()
    corrected = []

    for word in words:
        match = difflib.get_close_matches(word, COMMON_WORDS, n=1, cutoff=0.75)
        corrected.append(match[0] if match else word)

    return " ".join(corrected)

def basic_cleanup(query):
    query = query.lower().strip()
    query = re.sub(r'[^a-z0-9\s]', '', query)
    return query


def llm_correct_query(llm, query):
    prompt = f"""
You are a strict query correction system.

Fix ALL spelling mistakes and rewrite as a clean search query.

Query: {query}

Return ONLY corrected query.
"""

    try:
        response = llm.invoke(prompt)
        corrected = response.content.strip().lower()

        # 🔥 If LLM fails → fallback
        if corrected == query or len(corrected) < 5:
            return smart_fallback(query)

        return corrected

    except:
        return smart_fallback(query)


def normalize_query(llm, query):
    original_query = query

    cleaned = query.lower().strip()

    corrected = llm_correct_query(llm, cleaned)

    # 🔥 If LLM didn’t improve → use smart fallback
    if corrected == cleaned:
        corrected = smart_fallback(cleaned)

    return original_query, corrected