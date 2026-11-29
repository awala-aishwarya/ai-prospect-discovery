from app.platforms.base import BasePlatform


class LinkedInPlatform(BasePlatform):
    platform_name = "LinkedIn"
    site_filter = "(site:linkedin.com/in/ OR site:linkedin.com/company/)"