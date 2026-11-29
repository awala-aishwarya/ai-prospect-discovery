from app.schemas import SearchIntent
from app.services.search_service import search_service


COUNTRY_CODES = {
    "united states": "us",
    "united states of america": "us",
    "usa": "us",
    "us": "us",
    "united kingdom": "gb",
    "uk": "gb",
    "india": "in",
    "united arab emirates": "ae",
    "uae": "ae",
    "canada": "ca",
    "australia": "au",
    "germany": "de",
    "france": "fr",
    "singapore": "sg",
}


class BasePlatform:

    platform_name = ""
    site_filter = ""

    def build_query(self, intent: SearchIntent) -> str:

        location = ", ".join(
            dict.fromkeys(
                value
                for value in [
                    intent.location.city,
                    intent.location.state,
                    intent.location.country,
                ]
                if value
            )
        )

        audience = intent.audience.strip()
        interest = intent.interest.strip()

        if interest.lower() in audience.lower():
            topic = audience
        else:
            topic = f"{audience} {interest}"

        hobby_terms = {
            "lovers", "fans", "enthusiasts",
            "hobbyists", "supporters",
        }

        is_hobby = any(
            term in audience.lower().split()
            for term in hobby_terms
        )

        if is_hobby:
            topic = (
                f'{interest} '
                '(club OR community OR supporters OR creator)'
            )

        query = f"{topic} {location}".strip()

        if self.site_filter:
            query = f"{self.site_filter} {query}"

        return query

    def get_country_code(self, intent: SearchIntent) -> str:

        country = (
            intent.location.country or ""
        ).strip().lower()

        return COUNTRY_CODES.get(country, "us")

    async def discover(
        self,
        intent: SearchIntent,
    ) -> list[dict]:

        query = self.build_query(intent)

        results = await search_service.search(
            query=query,
            country_code=self.get_country_code(intent),
        )

        return [
            {
                **result,
                "platform": self.platform_name,
                "search_query": query,
            }
            for result in results
        ]