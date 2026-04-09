from agents.planner import planner_agent
from agents.reasoning import reasoning_agent
from agents.product_agent import run_product_agent
from agents.react_agent import react_agent
from agents.tools import search_web 

from utils.query_processor import normalize_query
from utils.image_fetcher import fetch_product_image
from utils.memory import get_context, update_memory, get_cached_decision


from langchain_ollama import OllamaLLM

llm = OllamaLLM(model="llama3:8b")

def decision_agent(query):

    print("\n[Original Query]:", query)

    # 🔥 CHECK MEMORY FIRST
    cached = get_cached_decision(query)
    if cached:
        print("[Using Cached Result]")
        return cached

    # =========================
    # 🔹 QUERY NORMALIZATION
    # =========================
    original_query, query = normalize_query(llm, query)

    print("[Normalized Query]:", query)

    # =========================
    # 🧠 MEMORY
    # =========================
    context = get_context()

    # =========================
    # 🧠 PLANNER AGENT
    # =========================
    plan = planner_agent(query, context)

    # =========================
    # 🌐 WEB SEARCH
    # =========================
    search_query = f"Top 5 best {query} India with price and full specifications"
    cleaned_text = search_web(search_query) or ""

    # =========================
    # 🧠 REACT AGENT
    # =========================
    products = react_agent(query)

    # ✅ ADD THIS HERE
    if not products:
        print("[No Products Found] Skipping reasoning")
        return "No products found.\n\nTry increasing budget or simplifying query."

    # =========================
    # 🧠 REASONING AGENT
    # =========================
    decision = reasoning_agent(query, plan, products)

    # =========================
    # 💾 MEMORY UPDATE
    # =========================
    update_memory(query, decision)

    return decision



# from agents.planner import planner_agent
# from agents.reasoning import reasoning_agent
# from agents.product_agent import run_product_agent
# from agents.react_agent import react_agent
# from agents.tools import search_web 

# from utils.query_processor import normalize_query
# from utils.memory import get_context, update_memory
# from utils.image_fetcher import fetch_product_image   # ✅ NEW

# from langchain_ollama import OllamaLLM

# llm = OllamaLLM(model="llama3:8b")


# def decision_agent(query):

#     print("\n[Original Query]:", query)

#     # =========================
#     # 🔹 QUERY NORMALIZATION
#     # =========================
#     original_query, query = normalize_query(llm, query)

#     print("[Normalized Query]:", query)

#     if original_query != query:
#         print(f"[Auto-Corrected]: {query}")

#     # =========================
#     # 🧠 MEMORY
#     # =========================
#     context = get_context()
#     print("\n[Memory Context]:", context)

#     # =========================
#     # 🧠 PLANNER AGENT
#     # =========================
#     print("\n[Planner Agent Working...]\n")
#     plan = planner_agent(query, context)
#     print(plan)

#     # =========================
#     # 🌐 WEB SEARCH
#     # =========================
#     print("\n[Web Search Tool Running...]\n")

#     search_query = f"Top 5 best {query} India with price and full specifications"
#     print("Enriched Query:", search_query)

#     cleaned_text = search_web(search_query)

#     if not cleaned_text:
#         print("[Search Failed or Empty Response]")
#         cleaned_text = ""

#     # =========================
#     # 🧠 REACT AGENT
#     # =========================
#     products = react_agent(query)

#     # =========================
#     # 🖼 ADD IMAGES (NEW)
#     # =========================
#     # for product in products:
#     #     try:
#     #         product["image"] = fetch_product_image(product.get("name", ""))
#     #     except:
#     #         product["image"] = None
#     # keep react_agent only
#     products = react_agent(query)

#     # =========================
#     # 🧠 REASONING AGENT
#     # =========================
#     print("\n[Reasoning Agent Working...]\n")

#     decision = reasoning_agent(query, plan, products)

#     # =========================
#     # 💾 MEMORY UPDATE
#     # =========================
#     update_memory(query, decision)

#     return decision


# # =========================
# # 🚀 ENTRY POINT
# # =========================
# if __name__ == "__main__":
#     query = input("Enter your decision problem: ")

#     result = decision_agent(query)

#     print("\n==============================")
#     print("🔥 FINAL DECISION")
#     print("==============================\n")

#     print(result)