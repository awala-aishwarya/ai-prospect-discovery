import re
import unicodedata

from app.schemas import Prospect, SocialLink


class DeduplicationService:

    @staticmethod
    def normalize_name(name: str) -> str:

        name = unicodedata.normalize("NFKC", name)
        name = name.casefold()
        name = re.sub(r"[^\w\s]", "", name)

        return " ".join(name.split())

    @staticmethod
    def normalize_location(location: str | None) -> str:

        if not location:
            return ""

        location = unicodedata.normalize("NFKC", location)
        location = location.casefold()

        # Normalize geographical abbreviations.
        location = re.sub(
            r"\bd\.?\s*c\.?\b", "dc", location
        )

        location = re.sub(
            r"\bu\.?\s*s\.?\s*a\.?\b",
            "united states",
            location,
        )

        location = re.sub(
            r"\bu\.?\s*s\.?\b",
            "united states",
            location,
        )

        location = re.sub(
            r"\bu\.?\s*k\.?\b",
            "united kingdom",
            location,
        )

        location = re.sub(
            r"\bu\.?\s*a\.?\s*e\.?\b",
            "united arab emirates",
            location,
        )

        # Normalize equivalent geographical names.
        location = re.sub(
            r"\bdistrict of columbia\b",
            "dc",
            location,
        )

        location = re.sub(
            r"\bnyc\b",
            "new york city",
            location,
        )

        location = re.sub(
            r"\bahmadabad\b",
            "ahmedabad",
            location,
        )

        # Remove punctuation and extra whitespace.
        location = re.sub(r"[^\w\s]", " ", location)
        location = " ".join(location.split())

        # Normalize Washington DC variations.
        if re.fullmatch(
            r"washington dc(?: dc)*(?: united states)?",
            location,
        ):
            return "washington dc"

        # Normalize London variations.
        if re.fullmatch(
            r"london(?: area)?(?: england)?(?: united kingdom)?",
            location,
        ):
            return "london united kingdom"

        # Normalize Dubai variations.
        if re.fullmatch(
            r"dubai(?: united arab emirates)?",
            location,
        ):
            return "dubai united arab emirates"

        return location

    def consolidate(
        self,
        candidates: list[dict],
    ) -> list[Prospect]:

        prospects = []
        identity_index = {}
        seen_urls = set()

        for candidate in candidates:

            name = candidate["name"].strip()
            location = candidate.get("location")
            url = candidate["url"]
            platform = candidate["platform"]

            if not name or url in seen_urls:
                continue

            normalized_name = self.normalize_name(name)

            normalized_location = self.normalize_location(
                location
            )

            if not normalized_name:
                continue

            identity_key = (
                normalized_name,
                normalized_location,
            )

            social_link = SocialLink(
                platform=platform,
                link=url,
            )

            existing = None

            # Consolidate candidates when normalized
            # names and locations match.
            if normalized_location:
                existing = identity_index.get(identity_key)

            if existing is not None:

                if not any(
                    item.link == url
                    for item in existing.social_link
                ):
                    existing.social_link.append(social_link)

            else:

                prospect = Prospect(
                    name=name,
                    location=location,
                    social_link=[social_link],
                )

                prospects.append(prospect)

                if normalized_location:
                    identity_index[identity_key] = prospect

            seen_urls.add(url)

        return prospects


deduplication_service = DeduplicationService()