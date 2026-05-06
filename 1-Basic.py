import requests

urls = [
    "https://example.com",
    "https://httpbin.org/html",
    "https://quotes.toscrape.com/"
]

for url in urls:
    response = requests.get(url)
    print(url, response.status_code)