from app.utils.validators import (
    normalize_url,
    detect_platform,
    is_profile_url,
)


class ExtractionService:

    def extract_candidates(
        self,
        results: list[dict],
    ) -> list[dict]:

        candidates = []
        seen_urls = set()

        for result in results:

            # Contact discovery requires separate processing.
            if result.get("platform") in {"Email", "WhatsApp"}:
                continue

            url = normalize_url(result.get("link", ""))

            if not url or not is_profile_url(url):
                continue

            if url in seen_urls:
                continue

            title = result.get("title", "").strip()
            snippet = result.get("snippet", "").strip()

            if not title:
                continue

            platform = detect_platform(url)

            if not platform:
                continue

            seen_urls.add(url)

            candidates.append({
                "title": title,
                "url": url,
                "platform": platform,
                "snippet": snippet,
                "source": result.get("source", "Google"),
                "search_query": result.get("search_query", ""),
            })

        return candidates


extraction_service = ExtractionService()