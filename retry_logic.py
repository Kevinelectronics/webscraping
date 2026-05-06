from tenacity import retry, stop_after_attempt, wait_exponential
import requests

BLOCKED_STATUS_CODES = [403, 429, 503]

@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=2, max=30)
)
def fetch_with_retry(url):
    response = requests.get(
        url,
        headers=get_headers(),
        timeout=10
    )

    if response.status_code in BLOCKED_STATUS_CODES:
        raise Exception(f"Blocked or rate limited: {response.status_code}")

    response.raise_for_status()
    return response.text

for url in urls:
    try:
        html = fetch_with_retry(url)
        print(f"Success: {url} - {len(html)} chars")
    except Exception as e:
        print(f"Failed: {url} - {e}")