PROXIES = [
    "http://user:password@proxy1.example.com:8000",
    "http://user:password@proxy2.example.com:8000",
    "http://user:password@proxy3.example.com:8000",
]

def get_random_proxy():
    proxy = random.choice(PROXIES)
    return {
        "http": proxy,
        "https": proxy
    }

def fetch_with_proxy(url):
    proxy = get_random_proxy()

    response = requests.get(
        url,
        headers=get_headers(),
        proxies=proxy,
        timeout=10
    )

    if response.status_code in BLOCKED_STATUS_CODES:
        raise Exception(f"Proxy blocked: {response.status_code}")

    response.raise_for_status()
    return response.text