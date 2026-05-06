import asyncio
import httpx
import random

async def scrape_async(url, client):
    headers = get_headers()

    try:
        response = await client.get(
            url,
            headers=headers,
            timeout=10
        )

        return {
            "url": url,
            "status": response.status_code,
            "length": len(response.text)
        }

    except Exception as e:
        return {
            "url": url,
            "status": "error",
            "error": str(e)
        }

async def run_pipeline(urls):
    async with httpx.AsyncClient() as client:
        tasks = [scrape_async(url, client) for url in urls]
        results = await asyncio.gather(*tasks)

    return results

results = asyncio.run(run_pipeline(urls))

for result in results:
    print(result)