from app.platforms.base import BasePlatform


class WhatsAppPlatform(BasePlatform):
    platform_name = "WhatsApp"
    site_filter = '"WhatsApp" "business contact"'

    def build_query(self, intent):
        return super().build_query(intent) + " official website"