import requests
import os
import re

SERPER_API_KEY = os.getenv("SERPER_API_KEY")


def extract_rating_and_reviews(snippet):
    rating = None
    reviews = None

    rating_match = re.search(r'(\d\.\d)', snippet)
    if rating_match:
        rating = float(rating_match.group(1))

    review_match = re.search(r'([\d,]+)\s+reviews', snippet.lower())
    if review_match:
        reviews = int(review_match.group(1).replace(",", ""))

    return rating, reviews


def search_web(query):
    url = "https://google.serper.dev/search"

    payload = {"q": query, "num": 5}

    headers = {
        "X-API-KEY": SERPER_API_KEY,
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        data = response.json()

        enriched_results = []

        for item in data.get("organic", []):
            snippet = item.get("snippet", "")
            rating, reviews = extract_rating_and_reviews(snippet)

            enriched_results.append({
                "title": item.get("title"),
                "snippet": snippet,
                "link": item.get("link"),
                "rating": rating,
                "reviews": reviews
            })

        return enriched_results

    except Exception as e:
        print("[Search Error]:", e)
        return []