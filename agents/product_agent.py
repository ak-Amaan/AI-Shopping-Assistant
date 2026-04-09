import re
from utils.data_extractor import extract_structured_data

# 🔥 EMBEDDINGS
from sentence_transformers import SentenceTransformer, util

# =========================
# 🔥 LOAD MODEL (ONCE)
# =========================
model = SentenceTransformer('all-MiniLM-L6-v2')

# 🔥 CACHE (VERY IMPORTANT)
embedding_cache = {}


# =========================
# 🔹 NORMALIZE NAME
# =========================
def normalize_name(name):
    name = name.lower()
    name = re.sub(r'\d+', '', name)
    name = re.sub(r'[^\w\s]', '', name)
    return " ".join(name.split())


# =========================
# 🔹 EXTRACT BUDGET
# =========================
def extract_budget(query):
    match = re.search(r'under\s*(\d+)', query.lower())
    return int(match.group(1)) if match else None


# =========================
# 🔥 ROBUST PRICE PARSER
# =========================
def parse_price(price_str):
    if not price_str:
        return None

    try:
        price_str = price_str.replace(",", "")
        match = re.search(r'\d+', price_str)
        if match:
            return int(match.group())
    except:
        pass

    return None


# =========================
# 🔥 EMBEDDING WITH CACHE
# =========================
def get_embedding(text):
    if text in embedding_cache:
        return embedding_cache[text]

    emb = model.encode(text, convert_to_tensor=True)
    embedding_cache[text] = emb
    return emb


# =========================
# 🔥 SEMANTIC RELEVANCE
# =========================
def is_relevant_product(name, query_emb, threshold=0.35):
    try:
        name_emb = get_embedding(name)
        score = util.cos_sim(query_emb, name_emb).item()

        print(f"[Relevance Score] {name} → {score:.2f}")

        return score >= threshold

    except Exception as e:
        print("[Embedding Error]:", e)
        return True  # fallback


# =========================
# 🔥 FILTER PRODUCTS
# =========================
def filter_products(products, query, budget):

    filtered = []

    # 🔥 compute query embedding ONCE
    query_emb = get_embedding(query)

    for p in products:

        if not isinstance(p, dict):
            continue

        name = p.get("name")
        price_str = p.get("price")

        if not name:
            continue

        # 🔥 SEMANTIC FILTER
        if not is_relevant_product(name, query_emb):
            continue

        price = parse_price(price_str)

        # ✅ KEEP EVEN IF PRICE MISSING
        if price is None:
            p["numeric_price"] = None
            filtered.append(p)
            continue

        # ✅ APPLY BUDGET ONLY IF PRICE EXISTS
        if budget is not None and price > budget:
            continue

        p["numeric_price"] = price
        filtered.append(p)

    return filtered


# =========================
# 🔥 REMOVE DUPLICATES
# =========================
def remove_duplicates(products):
    unique = {}

    for p in products:
        key = normalize_name(p["name"])
        if key not in unique:
            unique[key] = p

    return list(unique.values())


# =========================
# 🔥 SCORING SYSTEM
# =========================
def score_product(p):
    score = 0

    features = " ".join(p.get("features", [])).lower()

    if any(x in features for x in ["camera", "mp"]):
        score += 2

    if any(x in features for x in ["battery", "mah"]):
        score += 2

    if any(x in features for x in ["5g"]):
        score += 2

    price = p.get("numeric_price")
    if price:
        score += max(0, 5 - (price / 10000))

    return score


# =========================
# 🔥 MAIN PRODUCT AGENT
# =========================
def run_product_agent(query, cleaned_text):

    print("\n[Generic Product Extraction Running...]\n")

    try:
        data = extract_structured_data(query, cleaned_text)
    except:
        print("[Extractor Failed]")
        return []

    print("[Extracted Structured Data]:", data)

    if not data or not isinstance(data, list):
        return []

    budget = extract_budget(query)
    print("[Detected Budget]:", budget)

    # =========================
    # FIRST PASS
    # =========================
    filtered = filter_products(data, query, budget)
    filtered = remove_duplicates(filtered)

    print("[After Budget Filter]:", filtered)

    # =========================
    # 🔥 FALLBACK
    # =========================
    if len(filtered) < 2:
        print("\n[Fallback Triggered]\n")

        fallback = []

        for p in data:
            if isinstance(p, dict) and p.get("name"):
                fallback.append({
                    "name": p.get("name"),
                    "price": p.get("price"),
                    "features": p.get("features", []),
                    "numeric_price": parse_price(p.get("price"))
                })

        filtered.extend(fallback)
        filtered = remove_duplicates(filtered)

    if not filtered:
        print("[No products found]")
        return []

    # =========================
    # FINAL RANKING
    # =========================
    ranked = sorted(filtered, key=score_product, reverse=True)

    print("[Top Ranked Products]:", ranked[:4])

    # ensure metadata fields exist
    for p in ranked:
        p["rating"] = p.get("rating")
        p["reviews"] = p.get("reviews")
        p["link"] = p.get("link")

    return ranked[:4]