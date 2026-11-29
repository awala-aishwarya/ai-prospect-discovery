from app.platforms.base import BasePlatform


class FacebookPlatform(BasePlatform):
    platform_name = "Facebook"
    site_filter = "site:facebook.com"