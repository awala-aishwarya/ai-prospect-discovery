import asyncio
import logging

from app.schemas import SearchIntent

from app.platforms.google import GooglePlatform
from app.platforms.linkedin import LinkedInPlatform
from app.platforms.x_platform import XPlatform
from app.platforms.youtube import YouTubePlatform
from app.platforms.instagram import InstagramPlatform
from app.platforms.facebook import FacebookPlatform
from app.platforms.threads import ThreadsPlatform
from app.platforms.whatsapp import WhatsAppPlatform
from app.platforms.email import EmailPlatform


logger = logging.getLogger(__name__)


class ProspectService:

    def __init__(self):

        self.platforms = [
            GooglePlatform(),
            LinkedInPlatform(),
            XPlatform(),
            YouTubePlatform(),
            InstagramPlatform(),
            FacebookPlatform(),
            ThreadsPlatform(),
            WhatsAppPlatform(),
            EmailPlatform(),
        ]

    async def discover_all(
        self,
        intent: SearchIntent,
    ) -> dict:

        semaphore = asyncio.Semaphore(3)

        async def discover_platform(platform):

            async with semaphore:

                try:
                    results = await platform.discover(intent)

                    return {
                        "platform": platform.platform_name,
                        "success": True,
                        "results": results,
                    }

                except Exception as exc:

                    logger.warning(
                        "%s discovery failed: %s",
                        platform.platform_name,
                        type(exc).__name__,
                    )

                    return {
                        "platform": platform.platform_name,
                        "success": False,
                        "results": [],
                        "error": type(exc).__name__,
                    }

        responses = await asyncio.gather(
            *[
                discover_platform(platform)
                for platform in self.platforms
            ]
        )

        all_results = []
        platform_status = {}

        for response in responses:

            platform = response["platform"]
            results = response["results"]

            platform_status[platform] = {
                "success": response["success"],
                "result_count": len(results),
            }

            if not response["success"]:
                platform_status[platform]["error"] = (
                    response.get("error")
                )

            all_results.extend(results)

        return {
            "total_results": len(all_results),
            "platform_status": platform_status,
            "results": all_results,
        }


prospect_service = ProspectService()