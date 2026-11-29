from app.platforms.base import BasePlatform


class EmailPlatform(BasePlatform):
    platform_name = "Email"
    site_filter = '"business contact" "email"'

    def build_query(self, intent):
        return super().build_query(intent) + " official website"