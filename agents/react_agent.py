from agents.tools import search_web
from agents.product_agent import run_product_agent


def react_agent(query, max_steps=3):

    print("\n[ReAct Agent Started]\n")

    all_products = []

    for step in range(max_steps):

        if step == 0:
            search_query = f"Top 5 best {query} India with price and specs"
        else:
            search_query = f"best alternatives {query} India"

        results = search_web(search_query)

        if not results:
            continue

        # convert snippets → LLM input
        cleaned_text = " ".join([r["snippet"] for r in results])

        products = run_product_agent(query, cleaned_text)

        # 🔥 ATTACH REAL DATA
        for p in products:
            for r in results:
                if p["name"].lower() in r["title"].lower():
                    p["rating"] = r.get("rating")
                    p["reviews"] = r.get("reviews")
                    p["link"] = r.get("link")
                    break

        all_products.extend(products)

        if len(all_products) >= 4:
            break

    return deduplicate(all_products)[:4]


def deduplicate(products):
    seen = set()
    unique = []

    for p in products:
        name = p["name"].lower()
        if name not in seen:
            seen.add(name)
            unique.append(p)

    return unique