from app.platforms.base import BasePlatform


class XPlatform(BasePlatform):
    platform_name = "X"
    site_filter = "(site:x.com OR site:twitter.com)"