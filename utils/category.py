def detect_category(query):
    query = query.lower()

    if any(word in query for word in ["laptop", "notebook"]):
        return "laptop"
    elif any(word in query for word in ["phone", "mobile", "smartphone"]):
        return "mobile"
    elif any(word in query for word in ["tv", "television"]):
        return "tv"
    
    return "general"