import requests
import os

SERPER_API_KEY = os.getenv("SERPER_API_KEY")

def fetch_product_image(product_name):
    try:
        url = "https://google.serper.dev/images"

        payload = {
            "q": product_name,
            "num": 3
        }

        headers = {
            "X-API-KEY": SERPER_API_KEY,
            "Content-Type": "application/json"
        }

        response = requests.post(url, json=payload, headers=headers)

        if response.status_code == 200:
            data = response.json()
            images = data.get("images", [])

            if images:
                return images[0].get("imageUrl")

        return None

    except Exception as e:
        print(f"[Image Fetch Error]: {e}")
        return None