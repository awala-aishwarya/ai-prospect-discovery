from app.platforms.base import BasePlatform


class YouTubePlatform(BasePlatform):
    platform_name = "YouTube"
    site_filter = "(site:youtube.com/@ OR site:youtube.com/channel/)"
    