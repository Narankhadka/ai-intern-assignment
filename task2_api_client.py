"""Task 2: fetch posts from a public API with error handling + fallback."""
import logging

import requests

API_URL = "https://jsonplaceholder.typicode.com/posts"
TIMEOUT = 10

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

FALLBACK_DOCS = [
    {"doc_id": 0, "title": "Mock document one",
     "content": "Fallback content used when the API is unavailable.",
     "word_count": 8},
    {"doc_id": -1, "title": "Mock document two",
     "content": "Second fallback document so downstream code keeps working.",
     "word_count": 9},
]


def transform_post(post):
    return {
        "doc_id": post["id"],
        "title": post["title"].strip(),
        "content": post["body"].replace("\n", " ").strip(),
        "word_count": len(post["body"].split()),
    }


def fetch_posts(url=API_URL, limit=5):
    """Return `limit` cleaned posts, or fallback docs if anything fails."""
    logger.info("Request started: GET %s", url)
    try:
        response = requests.get(url, timeout=TIMEOUT)
        response.raise_for_status()
        posts = response.json()[:limit]
        docs = [transform_post(p) for p in posts]
        logger.info("Request succeeded: fetched %d posts", len(docs))
        return docs
    except requests.exceptions.Timeout:
        logger.error("Request timed out after %ss", TIMEOUT)
    except requests.exceptions.ConnectionError:
        logger.error("Connection error: could not reach %s", url)
    except requests.exceptions.HTTPError as e:
        logger.error("HTTP error: %s", e)
    except (ValueError, KeyError, TypeError) as e:
        logger.error("Unexpected response format: %s", e)
    except requests.exceptions.RequestException as e:
        logger.error("Request failed: %s", e)

    logger.warning("Using %d fallback mock documents", len(FALLBACK_DOCS))
    return FALLBACK_DOCS


if __name__ == "__main__":
    for doc in fetch_posts():
        print(doc["doc_id"], "|", doc["title"], "|", doc["word_count"], "words")
