from app.platforms.base import BasePlatform


class ThreadsPlatform(BasePlatform):
    platform_name = "Threads"
    site_filter = "(site:threads.net OR site:threads.com)"