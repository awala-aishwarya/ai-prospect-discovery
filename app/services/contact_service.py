import asyncio
import logging
import re

from urllib.parse import urlsplit

from app.schemas import Prospect, SocialLink
from app.services.search_service import search_service

from app.utils.validators import (
    normalize_email,
    normalize_phone,
    normalize_whatsapp,
)


logger = logging.getLogger(__name__)


class ContactService:

    BUSINESS_EMAIL_PREFIXES = {
        "info", "contact", "hello", "sales",
        "support", "office", "enquiries",
        "inquiries", "business", "admin",
        "marketing", "booking", "reservations",
        "reception", "customerservice", "help",
    }

    def get_domain(self, url: str) -> str:

        try:
            host = urlsplit(url).hostname or ""
            return host.lower().removeprefix("www.")
        except ValueError:
            return ""

    def add_link(
        self,
        prospect: Prospect,
        platform: str,
        link: str,
    ):

        if not any(
            item.link == link
            for item in prospect.social_link
        ):
            prospect.social_link.append(
                SocialLink(
                    platform=platform,
                    link=link,
                )
            )

    def extract_contacts(
        self,
        prospect: Prospect,
        results: list[dict],
        domains: set[str],
        region: str,
    ):

        for result in results:

            source_url = result.get("link", "")
            source_domain = self.get_domain(source_url)

            # Accept evidence only from the associated
            # business website.
            if source_domain not in domains:
                continue

            evidence = (
                result.get("title", "") + " " +
                result.get("snippet", "")
            )

            # Extract public role-based business emails.
            emails = re.findall(
                r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
                evidence,
            )

            for email in emails:

                normalized = normalize_email(email)

                if not normalized:
                    continue

                prefix, email_domain = normalized.rsplit(
                    "@", 1
                )

                if (
                    prefix.lower()
                    not in self.BUSINESS_EMAIL_PREFIXES
                ):
                    continue

                if email_domain.lower() not in domains:
                    continue

                self.add_link(
                    prospect,
                    "Email",
                    normalized,
                )

            # Extract explicitly published business phones.
            phones = re.findall(
                r"(?:business phone|office phone|"
                r"customer service|reservations|"
                r"telephone|phone|tel|call us|"
                r"contact number|call)"
                r"\s*[:\-]?\s*"
                r"(\+?\d[\d\s().-]{7,20}\d)",
                evidence,
                flags=re.IGNORECASE,
            )

            for phone in phones:

                normalized = normalize_phone(
                    phone,
                    region,
                )

                if normalized:

                    self.add_link(
                        prospect,
                        "Phone",
                        f"tel:{normalized}",
                    )

            # Extract explicitly published WhatsApp links.
            whatsapp_links = re.findall(
                r"https://wa\.me/[1-9]\d{6,14}",
                evidence,
                flags=re.IGNORECASE,
            )

            for url in whatsapp_links:

                normalized = normalize_whatsapp(url)

                if normalized:

                    self.add_link(
                        prospect,
                        "WhatsApp",
                        normalized,
                    )

    async def search_business_contacts(
        self,
        domain: str,
        region: str,
    ) -> list[dict]:

        query = (
            f"site:{domain} "
            "(contact OR email OR telephone "
            "OR reservations OR WhatsApp)"
        )

        country_code = region.lower()

        if country_code == "uk":
            country_code = "gb"

        try:

            return await search_service.search(
                query=query,
                country_code=country_code,
                num_results=5,
            )

        except Exception as exc:

            logger.warning(
                "Business contact search failed: %s",
                type(exc).__name__,
            )

            return []

    async def enrich_contacts(
        self,
        prospects: list[Prospect],
        results: list[dict],
        region: str = "US",
    ) -> list[Prospect]:

        semaphore = asyncio.Semaphore(3)

        async def enrich_prospect(prospect: Prospect):

            domains = {
                self.get_domain(item.link)
                for item in prospect.social_link
                if item.platform == "Google"
            }

            domains.discard("")

            if not domains:
                return

            # First reuse existing search evidence.
            self.extract_contacts(
                prospect,
                results,
                domains,
                region,
            )

            # Perform targeted contact searches.
            for domain in sorted(domains):

                async with semaphore:

                    contact_results = (
                        await self.search_business_contacts(
                            domain,
                            region,
                        )
                    )

                self.extract_contacts(
                    prospect,
                    contact_results,
                    domains,
                    region,
                )

        await asyncio.gather(
            *[
                enrich_prospect(prospect)
                for prospect in prospects
            ]
        )

        return prospects


contact_service = ContactService()