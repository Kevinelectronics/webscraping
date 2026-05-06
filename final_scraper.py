import random
import logging
import asyncio
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

URLS = [
    "https://example.com",
    "https://httpbin.org/html",
    "https://quotes.toscrape.com/"
]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/119 Safari/537.36",
]

PROXIES = [
    # Replace with real proxies if needed
    # "http://user:password@proxy1.example.com:8000",
    # "http://user:password@proxy2.example.com:8000",
]

BLOCKED_STATUS_CODES = [403, 429, 503]

logging.basicConfig(
    filename="scraper.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def get_headers():
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

def get_random_proxy():
    if not PROXIES:
        return None

    proxy = random.choice(PROXIES)

    return {
        "http://": proxy,
        "https://": proxy
    }

def is_valid_response(html):
    if not html:
        return False

    if len(html) < 500:
        return False

    blocked_keywords = [
        "captcha",
        "cloudflare",
        "access denied",
        "rate limit",
        "temporarily unavailable"
    ]

    html_lower = html.lower()

    for keyword in blocked_keywords:
        if keyword in html_lower:
            return False

    return True

async def scrape_async(url, client):
    headers = get_headers()
    proxy = get_random_proxy()

    try:
        response = await client.get(
            url,
            headers=headers,
            proxy=proxy,
            timeout=10
        )

        status = response.status_code
        html = response.text

        if status in BLOCKED_STATUS_CODES:
            logging.warning(f"Blocked: url={url} status={status}")
            return {
                "url": url,
                "status": status,
                "valid": False,
                "error": "blocked_or_rate_limited"
            }

        valid = is_valid_response(html)

        logging.info(
            f"url={url} status={status} valid={valid} length={len(html)}"
        )

        return {
            "url": url,
            "status": status,
            "valid": valid,
            "length": len(html)
        }

    except Exception as e:
        logging.error(f"url={url} error={str(e)}")

        return {
            "url": url,
            "status": "error",
            "valid": False,
            "error": str(e)
        }

async def run_pipeline(urls):
    async with httpx.AsyncClient() as client:
        tasks = [scrape_async(url, client) for url in urls]
        results = await asyncio.gather(*tasks)

    return results

if __name__ == "__main__":
    results = asyncio.run(run_pipeline(URLS))

    for result in results:
        print(result)