import asyncio
import logging

import httpx
from cachetools import TTLCache

from app.config import settings


logger = logging.getLogger(__name__)


class SearchServiceError(Exception):
    """Raised when the search API fails."""


class SearchService:

    def __init__(self):
        self.cache = TTLCache(
            maxsize=512,
            ttl=settings.CACHE_TTL,
        )

    async def search(
        self,
        query: str,
        country_code: str = "us",
        num_results: int | None = None,
    ) -> list[dict]:

        limit = num_results or settings.SEARCH_RESULTS_PER_PLATFORM

        cache_key = (
            query.strip().lower(),
            country_code,
            limit,
        )

        if cache_key in self.cache:
            return self.cache[cache_key]

        headers = {
            "X-API-KEY": settings.SERPER_API_KEY,
            "Content-Type": "application/json",
        }

        payload = {
            "q": query,
            "gl": country_code,
            "hl": "en",
            "num": limit,
        }

        async with httpx.AsyncClient(
            timeout=settings.REQUEST_TIMEOUT
        ) as client:

            for attempt in range(3):

                try:
                    response = await client.post(
                        settings.SERPER_API_URL,
                        headers=headers,
                        json=payload,
                    )

                    if response.status_code == 429:
                        if attempt == 2:
                            raise SearchServiceError(
                                "Search API rate limit exceeded"
                            )

                        await asyncio.sleep(2 ** attempt)
                        continue

                    response.raise_for_status()

                    data = response.json()

                    results = []

                    for item in data.get("organic", []):

                        link = item.get("link")

                        if not link:
                            continue

                        results.append({
                            "title": item.get("title", ""),
                            "link": link,
                            "snippet": item.get("snippet", ""),
                            "source": "Google",
                        })

                    self.cache[cache_key] = results

                    return results

                except httpx.TimeoutException as exc:

                    if attempt == 2:
                        raise SearchServiceError(
                            "Search API request timed out"
                        ) from exc

                    await asyncio.sleep(2 ** attempt)

                except httpx.HTTPStatusError as exc:

                    status = exc.response.status_code

                    if status >= 500 and attempt < 2:
                        await asyncio.sleep(2 ** attempt)
                        continue

                    logger.warning(
                        "Search API returned HTTP %s",
                        status,
                    )

                    raise SearchServiceError(
                        f"Search API returned HTTP {status}"
                    ) from exc

                except (httpx.RequestError, ValueError) as exc:

                    raise SearchServiceError(
                        "Unable to retrieve search results"
                    ) from exc

        raise SearchServiceError("Search request failed")


search_service = SearchService()