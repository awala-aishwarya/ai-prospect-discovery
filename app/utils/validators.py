import re
from urllib.parse import urlsplit, urlunsplit


def normalize_url(url: str) -> str | None:

    if not isinstance(url, str):
        return None

    try:
        parsed = urlsplit(url.strip())

        if parsed.scheme not in {"http", "https"}:
            return None

        if not parsed.hostname:
            return None

        if parsed.username or parsed.password:
            return None

        host = parsed.hostname.lower()

        if host.startswith("www."):
            host = host[4:]

        if host in {"localhost", "127.0.0.1"}:
            return None

        if "." not in host:
            return None

        path = parsed.path.rstrip("/") or "/"

        query = parsed.query if host == "facebook.com" else ""

        return urlunsplit(
            ("https", host, path, query, "")
        )

    except ValueError:
        return None


def detect_platform(url: str) -> str | None:

    normalized = normalize_url(url)

    if not normalized:
        return None

    host = urlsplit(normalized).hostname or ""

    domains = {
        "linkedin.com": "LinkedIn",
        "x.com": "X",
        "twitter.com": "X",
        "youtube.com": "YouTube",
        "instagram.com": "Instagram",
        "facebook.com": "Facebook",
        "threads.net": "Threads",
        "threads.com": "Threads",
        "wa.me": "WhatsApp",
        "whatsapp.com": "WhatsApp",
    }

    for domain, platform in domains.items():

        if host == domain or host.endswith("." + domain):
            return platform

    return "Google"


def is_profile_url(url: str) -> bool:

    normalized = normalize_url(url)

    if not normalized:
        return False

    parsed = urlsplit(normalized)
    platform = detect_platform(normalized)
    path = parsed.path.strip("/")

    parts = path.split("/") if path else []

    if platform == "LinkedIn":
        return bool(
            len(parts) == 2
            and parts[0] in {"in", "company"}
            and parts[1]
        )

    if platform == "X":

        blocked = {
            "home", "search", "explore", "intent",
            "share", "login", "i", "settings",
            "hashtag", "messages", "compose",
        }

        return bool(
            len(parts) == 1
            and parts[0].lower() not in blocked
            and re.fullmatch(r"[A-Za-z0-9_]{1,15}", parts[0])
        )

    if platform == "Instagram":

        blocked = {
            "p", "reel", "reels", "stories",
            "explore", "accounts", "direct",
            "about", "developer", "tv",
        }

        return bool(
            len(parts) == 1
            and parts[0].lower() not in blocked
            and re.fullmatch(r"[A-Za-z0-9_.]{1,30}", parts[0])
        )

    if platform == "YouTube":

        return bool(
            (
                len(parts) == 1
                and parts[0].startswith("@")
                and len(parts[0]) > 1
            )
            or (
                len(parts) == 2
                and parts[0] in {"channel", "c", "user"}
            )
        )

    if platform == "Threads":
        return bool(
            len(parts) == 1
            and parts[0].startswith("@")
            and len(parts[0]) > 1
        )

    if platform == "Facebook":

        blocked = {
            "watch", "reel", "reels", "share",
            "groups", "events", "marketplace",
            "login", "help", "search", "stories",
            "posts", "videos", "photo.php",
        }

        return bool(
            len(parts) == 1
            and parts[0].lower() not in blocked
            and parts[0] != "profile.php"
        )

    if platform == "WhatsApp":
        # Contact links require separate validation.
        return False

    if platform == "Google":

        blocked_domains = {
            "google.com",
            "bing.com",
            "yahoo.com",
            "duckduckgo.com",
        }

        host = parsed.hostname or ""

        if any(
            host == domain or host.endswith("." + domain)
            for domain in blocked_domains
        ):
            return False

        # Only candidate official website homepages.
        # Relevance and authenticity are checked later.
        return path == ""

    return False

import phonenumbers

from email_validator import (
    validate_email,
    EmailNotValidError,
)


def normalize_email(email: str) -> str | None:

    if not isinstance(email, str):
        return None

    try:
        result = validate_email(
            email.strip().removeprefix("mailto:"),
            check_deliverability=False,
        )

        return result.normalized

    except EmailNotValidError:
        return None


def normalize_phone(
    phone: str,
    region: str | None = None,
) -> str | None:

    if not isinstance(phone, str):
        return None

    try:
        number = phonenumbers.parse(
            phone.strip(),
            region,
        )

        if not phonenumbers.is_valid_number(number):
            return None

        return phonenumbers.format_number(
            number,
            phonenumbers.PhoneNumberFormat.E164,
        )

    except phonenumbers.NumberParseException:
        return None


def normalize_whatsapp(
    url: str,
) -> str | None:

    if not isinstance(url, str):
        return None

    try:
        parsed = urlsplit(url.strip())

        if parsed.scheme not in {"http", "https"}:
            return None

        if parsed.username or parsed.password:
            return None

        host = parsed.hostname or ""

        if host != "wa.me":
            return None

        number = parsed.path.strip("/")

        if not re.fullmatch(r"[1-9]\d{6,14}", number):
            return None

        normalized = normalize_phone("+" + number)

        if not normalized:
            return None

        return f"https://wa.me/{normalized.lstrip('+')}"

    except ValueError:
        return None