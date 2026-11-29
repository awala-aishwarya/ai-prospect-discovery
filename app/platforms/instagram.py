from app.platforms.base import BasePlatform


class InstagramPlatform(BasePlatform):
    platform_name = "Instagram"
    site_filter = "site:instagram.com"