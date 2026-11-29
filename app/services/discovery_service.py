import logging

from app.schemas import DiscoveryResponse

from app.services.query_service import query_service
from app.services.prospect_service import prospect_service
from app.services.extraction_service import extraction_service
from app.services.relevance_service import relevance_service
from app.services.deduplication_service import deduplication_service
from app.services.contact_service import contact_service

from app.platforms.base import BasePlatform


logger = logging.getLogger(__name__)


class DiscoveryService:

    async def discover(
        self,
        query: str,
    ) -> DiscoveryResponse:

        # Step 1: Understand the natural-language query.
        intent = await query_service.understand_query(query)

        # Step 2: Discover prospects across platforms.
        raw = await prospect_service.discover_all(intent)

        logger.info(
            "Raw results: %s",
            raw["total_results"],
        )

        logger.info(
            "Platform status: %s",
            raw["platform_status"],
        )

        if not any(
            status["success"]
            for status in raw["platform_status"].values()
        ):
            raise RuntimeError(
                "All platform discovery requests failed"
            )

        # Step 3: Extract and validate candidate profiles.
        candidates = extraction_service.extract_candidates(
            raw["results"]
        )

        logger.info(
            "Filtered candidates: %s",
            len(candidates),
        )

        # Step 4: Evaluate candidate relevance.
        relevant = await relevance_service.evaluate(
            intent,
            candidates,
        )

        logger.info(
            "Relevant candidates: %s",
            len(relevant),
        )

        # Step 5: Consolidate duplicate prospects.
        prospects = deduplication_service.consolidate(
            relevant
        )

        # Step 6: Discover public business contacts.
        region = BasePlatform().get_country_code(
            intent
        ).upper()

        prospects = await contact_service.enrich_contacts(
            prospects,
            raw["results"],
            region=region,
        )

        logger.info(
            "Final prospect records: %s",
            len(prospects),
        )

        # Step 7: Return the structured API response.
        return DiscoveryResponse(
            success=True,
            query=query,
            total_prospects=len(prospects),
            prospects=prospects,
        )


discovery_service = DiscoveryService()