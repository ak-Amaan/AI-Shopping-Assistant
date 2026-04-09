import requests
import os

SERPER_API_KEY = os.getenv("SERPER_API_KEY")


def get_product_meta(query):
    url = "https://google.serper.dev/search"

    payload = {
        "q": query,
        "num": 1
    }

    headers = {
        "X-API-KEY": SERPER_API_KEY,
        "Content-Type": "application/json"
    }

    try:
        res = requests.post(url, json=payload, headers=headers)
        data = res.json()

        # 🔗 Get product link
        link = None
        if data.get("organic"):
            link = data["organic"][0].get("link")

        return {
            "link": link
        }

    except Exception as e:
        print("[Meta Error]:", e)
        return {"link": None}
    

def get_product_image(query):
    url = "https://google.serper.dev/images"

    payload = {
        "q": query,
        "num": 1
    }

    headers = {
        "X-API-KEY": SERPER_API_KEY,
        "Content-Type": "application/json"
    }

    try:
        res = requests.post(url, json=payload, headers=headers)
        data = res.json()

        return data["images"][0]["imageUrl"]

    except:
        return None