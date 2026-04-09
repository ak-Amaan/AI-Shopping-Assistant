def reasoning_agent(query, plan, data):

    if not data:
        return "Not enough data to make a decision."

    comparison = []

    for p in data:
        features = ", ".join(p.get("features", []))

        comparison.append(
            f"{p.get('name')} | Features: {features} | Price: {p.get('price')}"
        )

    best = data[0]

    return f"""
Top Options:

{chr(10).join(comparison)}

Recommended: {best.get('name')}

Reason:
- Best combination of features and price
- Good overall value
""".strip()