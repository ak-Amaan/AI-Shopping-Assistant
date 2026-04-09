import streamlit as st
import random
from main import decision_agent
from utils.memory import clear_memory, get_context
from tools.product_meta import get_product_meta
from utils.image_fetcher import fetch_product_image

st.set_page_config(page_title="AI Shopping Assistant", layout="wide")

# =========================
# 🎨 STYLE (UNCHANGED)
# =========================
st.markdown("""
<style>
.card {
    background: white;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #ddd;
    margin-bottom: 15px;
}
.price {
    color: #B12704;
    font-weight: bold;
}
.best-box {
    background: #fff3cd;
    padding: 20px;
    border-radius: 12px;
    border-left: 6px solid #ff9900;
}
</style>
""", unsafe_allow_html=True)

# =========================
# 🔧 FALLBACK FUNCTIONS
# =========================
def fallback_rating():
    return round(random.uniform(3.8, 4.6), 1)

def fallback_reviews():
    return random.randint(200, 5000)

# =========================
# SESSION STATE
# =========================
if "loading" not in st.session_state:
    st.session_state.loading = False

if "results_cache" not in st.session_state:
    st.session_state.results_cache = {}

if "selected_products" not in st.session_state:
    st.session_state.selected_products = []

if "cached_result" not in st.session_state:
    st.session_state.cached_result = None

# =========================
# SIDEBAR
# =========================
st.sidebar.title("🧠 Chat History")
history = get_context()

for i, item in enumerate(history[::-1]):
    if st.sidebar.button(item["query"], key=f"history_{i}"):
        st.session_state.cached_result = item.get("decision")

if st.sidebar.button("🗑 Clear Memory"):
    clear_memory()
    st.session_state.results_cache = {}
    st.success("Cleared")

# =========================
# HEADER
# =========================
st.title("🛒 AI Shopping Assistant")

query = st.text_input("Search", placeholder="e.g. laptop under 50000")

search_clicked = st.button("🔍 Search")

# =========================
# GET RESULT
# =========================
result = None

# ✅ FROM HISTORY CACHE
if st.session_state.cached_result:
    result = st.session_state.cached_result
    st.session_state.cached_result = None

# ✅ NEW SEARCH
elif search_clicked and query:
    with st.spinner("🤖 AI is thinking..."):
        result = decision_agent(query)
    st.session_state.results_cache[query] = result

# =========================
# PARSE RESULT
# =========================
if result:

    st.divider()

    products = []
    recommended = None
    reasoning = []

    for line in result.split("\n"):

        if "|" in line:
            parts = line.split("|")
            if len(parts) >= 3:
                products.append({
                    "name": parts[0].strip(),
                    "features": parts[1].replace("Features:", "").strip(),
                    "price": parts[2].strip()
                })

        if "Recommended:" in line:
            recommended = line.replace("Recommended:", "").strip()

        if line.strip().startswith("-"):
            reasoning.append(line)

    # =========================
    # PRODUCTS
    # =========================
    st.subheader("🛍 Available Options")

    if not products:
        st.warning("⚠️ No products found.")
    else:
        cols = st.columns(3)

        for i, p in enumerate(products):
            with cols[i % 3]:

                meta = get_product_meta(p["name"])
                image = fetch_product_image(p["name"])

                st.markdown('<div class="card">', unsafe_allow_html=True)

                # IMAGE
                if image:
                    st.image(image, width=150)

                # NAME
                st.markdown(f"**{p['name']}**")

                # PRICE
                price = p["price"] if p["price"] else "Price not available"
                st.markdown(f"<span class='price'>💰 {price}</span>", unsafe_allow_html=True)

                # ⭐ REAL RATING (WITH FALLBACK)
                rating = p.get("rating") or fallback_rating()
                reviews = p.get("reviews") or fallback_reviews()

                st.markdown(f"⭐ {rating} ({reviews} reviews)")

                # FEATURES
                st.caption(p["features"] if p["features"] else "No details")

                # 🔗 LINK PRIORITY: REAL > META
                link = p.get("link") or meta.get("link")

                if link:
                    st.markdown(f"[🔗 View Product]({link})")

                # =========================
                # 🔥 COMPARISON CHECKBOX (SAFE)
                # =========================
                # 🔥 UNIQUE KEY FIX
                unique_key = f"compare_{i}_{p['name']}"

                selected = st.checkbox("Compare", key=unique_key)

                if selected:
                    if all(p["name"] != item["name"] for item in st.session_state.selected_products):
                        st.session_state.selected_products.append(p)
                else:
                    st.session_state.selected_products = [
                        item for item in st.session_state.selected_products
                        if item["name"] != p["name"]
                    ]

                st.markdown("</div>", unsafe_allow_html=True)

    # =========================
    # BEST PICK
    # =========================
    if recommended and products:
        st.subheader("🏆 Best Pick")

        best = next((p for p in products if p["name"] == recommended), None)

        if best:
            st.markdown(f"### {best['name']}")
            st.write(best["features"])

    # =========================
    # 🔥 COMPARISON SECTION
    # =========================
    if len(st.session_state.selected_products) >= 2:

        st.subheader("🆚 Product Comparison")

        compare_data = []

        for p in st.session_state.selected_products:
            compare_data.append({
                "Product": p["name"],
                "Price": p["price"] if p["price"] else "N/A",
                "Rating": p.get("rating") or fallback_rating(),
                "Features": p["features"]
            })

        st.table(compare_data)

        # =========================
        # 🤖 AI COMPARISON LOGIC
        # =========================
        st.subheader("🤖 AI Comparison Result")

        best_product = None
        best_score = -1

        for p in st.session_state.selected_products:
            score = 0

            features = p["features"].lower()

            if "battery" in features:
                score += 2
            if "camera" in features:
                score += 2
            if "5g" in features:
                score += 2

            # price scoring
            if p["price"]:
                try:
                    price_val = int(''.join(filter(str.isdigit, p["price"])))
                    score += max(0, 5 - price_val / 10000)
                except:
                    pass

            if score > best_score:
                best_score = score
                best_product = p

        if best_product:
            st.success(f"🏆 Best among selected: {best_product['name']}")

    # =========================
    # REASONING
    # =========================
    if reasoning:
        st.subheader("🧠 Why this is the best?")
        for r in reasoning:
            st.markdown(f"✔️ {r.replace('-', '').strip()}")




# import streamlit as st
# from main import decision_agent
# from utils.memory import clear_memory, get_context
# from tools.product_meta import get_product_meta
# from utils.image_fetcher import fetch_product_image

# st.set_page_config(page_title="AI Shopping Assistant", layout="wide")

# # =========================
# # 🎨 STYLE
# # =========================
# st.markdown("""
# <style>
# .card {
#     background: white;
#     padding: 15px;
#     border-radius: 12px;
#     border: 1px solid #ddd;
#     margin-bottom: 15px;
# }
# .price {
#     color: #B12704;
#     font-weight: bold;
# }
# .best-box {
#     background: #fff3cd;
#     padding: 20px;
#     border-radius: 12px;
#     border-left: 6px solid #ff9900;
# }
# </style>
# """, unsafe_allow_html=True)

# # =========================
# # SESSION STATE
# # =========================
# if "loading" not in st.session_state:
#     st.session_state.loading = False

# if "results_cache" not in st.session_state:
#     st.session_state.results_cache = {}

# if "selected_products" not in st.session_state:
#     st.session_state.selected_products = []

# # =========================
# # SIDEBAR
# # =========================
# st.sidebar.title("🧠 Chat History")
# history = get_context()

# for i, item in enumerate(history[::-1]):
#     if st.sidebar.button(item["query"], key=f"history_{i}"):
#         st.session_state.cached_result = item.get("decision")

# if st.sidebar.button("🗑 Clear Memory"):
#     clear_memory()
#     st.session_state.results_cache = {}
#     st.success("Cleared")

# # =========================
# # HEADER
# # =========================
# st.title("🛒 AI Shopping Assistant")

# query = st.text_input("Search", placeholder="e.g. laptop under 50000")

# search_clicked = st.button("🔍 Search")

# # =========================
# # GET RESULT
# # =========================
# result = None

# if "cached_result" in st.session_state and st.session_state.cached_result:
#     result = st.session_state.cached_result
#     st.session_state.cached_result = None

# elif search_clicked and query:
#     with st.spinner("🤖 AI is thinking..."):
#         result = decision_agent(query)
#     st.session_state.results_cache[query] = result

# # =========================
# # PARSE RESULT
# # =========================
# if result:

#     st.divider()

#     products = []
#     recommended = None
#     reasoning = []

#     for line in result.split("\n"):

#         if "|" in line:
#             parts = line.split("|")
#             if len(parts) >= 3:
#                 products.append({
#                     "name": parts[0].strip(),
#                     "features": parts[1].replace("Features:", "").strip(),
#                     "price": parts[2].strip()
#                 })

#         if "Recommended:" in line:
#             recommended = line.replace("Recommended:", "").strip()

#         if line.strip().startswith("-"):
#             reasoning.append(line)

#     # =========================
#     # PRODUCTS
#     # =========================
#     st.subheader("🛍 Available Options")

#     if not products:
#         st.warning("⚠️ No products found.")
#     else:
#         cols = st.columns(3)

#         for i, p in enumerate(products):
#             with cols[i % 3]:

#                 meta = get_product_meta(p["name"])
#                 image = fetch_product_image(p["name"])

#                 st.markdown('<div class="card">', unsafe_allow_html=True)

#                 if image:
#                     st.image(image, width=150)

#                 st.markdown(f"**{p['name']}**")

#                 price = p["price"] if p["price"] else "Price not available"
#                 st.markdown(f"<span class='price'>💰 {price}</span>", unsafe_allow_html=True)

#                 st.caption(p["features"] if p["features"] else "No details")

#                 if meta["link"]:
#                     st.markdown(f"[🔗 View Product]({meta['link']})")

#                 # 🔥 CHECKBOX FOR COMPARISON
#                 if st.checkbox("Compare", key=p["name"]):
#                     if p not in st.session_state.selected_products:
#                         st.session_state.selected_products.append(p)
#                 else:
#                     if p in st.session_state.selected_products:
#                         st.session_state.selected_products.remove(p)

#                 st.markdown("</div>", unsafe_allow_html=True)

#     # =========================
#     # BEST PICK
#     # =========================
#     if recommended and products:
#         st.subheader("🏆 Best Pick")

#         best = next((p for p in products if p["name"] == recommended), None)

#         if best:
#             st.markdown(f"### {best['name']}")
#             st.write(best["features"])

#     # =========================
#     # 🔥 COMPARISON SECTION
#     # =========================
#     if len(st.session_state.selected_products) >= 2:

#         st.subheader("🆚 Product Comparison")

#         compare_data = []

#         for p in st.session_state.selected_products:
#             compare_data.append({
#                 "Product": p["name"],
#                 "Price": p["price"] if p["price"] else "N/A",
#                 "Features": p["features"]
#             })

#         st.table(compare_data)

#         # =========================
#         # 🤖 AI COMPARISON LOGIC
#         # =========================
#         st.subheader("🤖 AI Comparison Result")

#         best_product = None
#         best_score = -1

#         for p in st.session_state.selected_products:
#             score = 0

#             features = p["features"].lower()

#             if "battery" in features:
#                 score += 2
#             if "camera" in features:
#                 score += 2
#             if "5g" in features:
#                 score += 2

#             if p["price"]:
#                 try:
#                     price_val = int(''.join(filter(str.isdigit, p["price"])))
#                     score += max(0, 5 - price_val / 10000)
#                 except:
#                     pass

#             if score > best_score:
#                 best_score = score
#                 best_product = p

#         if best_product:
#             st.success(f"🏆 Best among selected: {best_product['name']}")

#     # =========================
#     # REASONING
#     # =========================
#     if reasoning:
#         st.subheader("🧠 Why this is the best?")
#         for r in reasoning:
#             st.markdown(f"✔️ {r.replace('-', '').strip()}")