from typing import Literal

from pydantic import BaseModel, Field, field_validator


class DiscoveryRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)

    @field_validator("query", mode="before")
    @classmethod
    def validate_query(cls, value):
        if not isinstance(value, str):
            raise ValueError("Query must be a string")

        value = value.strip()

        if not value:
            raise ValueError("Query cannot be empty")

        return value


class Location(BaseModel):
    city: str | None = None
    state: str | None = None
    country: str | None = None


class SearchIntent(BaseModel):
    interest: str
    audience: str
    location: Location
    target_type: Literal["individual", "business", "both"]


class SocialLink(BaseModel):
    platform: Literal[
        "Google",
        "LinkedIn",
        "X",
        "YouTube",
        "Instagram",
        "WhatsApp",
        "Facebook",
        "Email",
        "Threads",
        "Phone",
    ]
    link: str


class Prospect(BaseModel):
    name: str = Field(min_length=1)
    location: str | None = None
    social_link: list[SocialLink] = Field(default_factory=list)


class DiscoveryResponse(BaseModel):
    success: bool
    query: str
    total_prospects: int = Field(ge=0)
    prospects: list[Prospect] = Field(default_factory=list)