import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    # LLM configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv(
        "GEMINI_MODEL", "gemini-3.5-flash-lite"
    )

    # Search API configuration
    SERPER_API_KEY = os.getenv("SERPER_API_KEY", "")
    SERPER_API_URL = "https://google.serper.dev/search"

    # Application configuration
    APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT = int(os.getenv("APP_PORT", "4000"))

    # Discovery configuration
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "15"))
    SEARCH_RESULTS_PER_PLATFORM = int(
        os.getenv("SEARCH_RESULTS_PER_PLATFORM", "10")
    )
    CACHE_TTL = int(os.getenv("CACHE_TTL", "600"))

    @classmethod
    def validate(cls):
        missing = []

        if not cls.GEMINI_API_KEY.strip():
            missing.append("GEMINI_API_KEY")

        if not cls.SERPER_API_KEY.strip():
            missing.append("SERPER_API_KEY")

        if missing:
            raise RuntimeError(
                f"Missing environment variables: {', '.join(missing)}"
            )


settings = Settings()