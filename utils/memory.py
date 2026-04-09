import json
import os

MEMORY_FILE = "data/memory.json"


def clear_memory():
    save_memory({"history": []})
    print("[Memory Cleared]")


def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return {"history": []}

    with open(MEMORY_FILE, "r") as f:
        return json.load(f)


def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=4)


# 🔥 NEW: FAST LOOKUP
def get_cached_decision(query):
    memory = load_memory()

    for item in reversed(memory.get("history", [])):
        if item["query"].lower() == query.lower():
            return item["decision"]

    return None


# 🔥 UPDATED MEMORY SAVE (NO DUPLICATES)
def update_memory(query, decision):

    memory = load_memory()

    # ❌ skip bad
    if not decision:
        return

    # 🔥 REMOVE OLD SAME QUERY
    memory["history"] = [
        item for item in memory["history"]
        if item["query"].lower() != query.lower()
    ]

    memory["history"].append({
        "query": query,
        "decision": decision
    })

    save_memory(memory)
    print("[Memory Updated]")


# 🔹 FULL HISTORY (NOT JUST LAST 3)
def get_context():
    memory = load_memory()
    return memory.get("history", [])