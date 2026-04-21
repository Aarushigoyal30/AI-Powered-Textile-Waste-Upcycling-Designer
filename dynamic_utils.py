from ddgs import DDGS
import urllib.parse

import streamlit as st

@st.cache_data(show_spinner=False)
def fetch_product_image(query):
    """Fetch the first high-quality image URL from DuckDuckGo with retries and backoff."""
    import time
    for attempt in range(3):
        try:
            # Exponential backoff to handle rate limits
            time.sleep(2 * attempt + 1)
            # Positionally pass query to ensure compatibility between ddgs versions
            with DDGS() as ddgs:
                results = ddgs.images(
                    query,
                    region="wt-wt",
                    safesearch="moderate",
                    max_results=3
                )
                for r in results:
                    img_url = r.get("image")
                    if img_url and img_url.startswith("http"):
                        return img_url
        except Exception as e:
            if "403" in str(e):
                print(f"Rate limited on attempt {attempt+1}. Retrying...")
            else:
                print(f"DDG Search Attempt {attempt+1} Error: {e}")
    return None

import requests
from io import BytesIO
from PIL import Image

@st.cache_data(show_spinner=False)
def get_image_data(url):
    """Download image data into memory to bypass hotlinking protection."""
    if not url: return None
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        img = Image.open(BytesIO(response.content))
        return img
    except Exception as e:
        print(f"Image Load Error ({url}): {e}")
    return None

def generate_shopping_links(query):
    """Generate search URLs for Indian e-commerce stores."""
    encoded_query = urllib.parse.quote(query)
    
    # Amazon India Search
    amazon_url = f"https://www.amazon.in/s?k={encoded_query}"
    
    # Myntra Search
    myntra_url = f"https://www.myntra.com/{query.replace(' ', '-')}"
    
    return {
        "amazon": amazon_url,
        "myntra": myntra_url
    }
