import logging

from fastapi import FastAPI, HTTPException

from app.config import settings
from app.schemas import DiscoveryRequest, DiscoveryResponse
from app.services.discovery_service import discovery_service
from app.services.llm_service import LLMServiceError


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)

settings.validate()


app = FastAPI(
    title="AI-Powered Multi-Platform Prospect Discovery API",
    description=(
        "Discover relevant public professional profiles, "
        "organizations and business contacts using "
        "natural-language queries."
    ),
    version="1.0.0",
)


@app.post(
    "/prospect-discovery",
    response_model=DiscoveryResponse,
)
async def discover_prospects(
    request: DiscoveryRequest,
):

    try:

        return await discovery_service.discover(
            request.query
        )

    except LLMServiceError as exc:

        logger.error("LLM processing failed")

        raise HTTPException(
            status_code=502,
            detail="AI processing service is unavailable",
        ) from exc

    except Exception as exc:

        logger.exception("Prospect discovery failed")

        raise HTTPException(
            status_code=500,
            detail="Prospect discovery could not be completed",
        ) from exc