"""Pydantic schemas for sixsense-mcp server."""

from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class IdentifyVisitorInput(BaseModel):
    """Input schema for identifying a visitor by IP address."""

    model_config = {"extra": "forbid"}

    ip_address: str = Field(
        ...,
        description="The IP address to look up",
        min_length=7,
        max_length=45,
    )

    @field_validator("ip_address")
    @classmethod
    def validate_ip_address(cls, v: str) -> str:
        """Basic validation for IP address format."""
        if not v or v.isspace():
            raise ValueError("IP address cannot be empty or whitespace")
        return v.strip()


class EnrichAccountInput(BaseModel):
    """Input schema for enriching account data by domain."""

    model_config = {"extra": "forbid"}

    domain: str = Field(
        ...,
        description="The company domain to enrich (e.g., example.com)",
        min_length=3,
        max_length=253,
    )

    @field_validator("domain")
    @classmethod
    def validate_domain(cls, v: str) -> str:
        """Validate domain format."""
        if not v or v.isspace():
            raise ValueError("Domain cannot be empty or whitespace")
        stripped = v.strip().lower()
        if stripped.startswith("http://") or stripped.startswith("https://"):
            raise ValueError("Domain should not include protocol prefix")
        return stripped


class EnrichEmailInput(BaseModel):
    """Input schema for enriching account data by email."""

    model_config = {"extra": "forbid"}

    email: str = Field(
        ...,
        description="The email address to extract domain and enrich",
        min_length=5,
        max_length=254,
    )

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        """Validate email format."""
        if not v or v.isspace():
            raise ValueError("Email cannot be empty or whitespace")
        stripped = v.strip()
        if "@" not in stripped:
            raise ValueError("Email must contain @ symbol")
        return stripped.lower()


class GetIntentScoreInput(BaseModel):
    """Input schema for getting intent score for an account."""

    model_config = {"extra": "forbid"}

    domain: str = Field(
        ...,
        description="The company domain to get intent score for",
        min_length=3,
        max_length=253,
    )

    @field_validator("domain")
    @classmethod
    def validate_domain(cls, v: str) -> str:
        """Validate domain format."""
        if not v or v.isspace():
            raise ValueError("Domain cannot be empty or whitespace")
        stripped = v.strip().lower()
        if stripped.startswith("http://") or stripped.startswith("https://"):
            raise ValueError("Domain should not include protocol prefix")
        return stripped


BuyingStage = Literal["awareness", "consideration", "decision", "purchase"]


class ListBuyingStageAccountsInput(BaseModel):
    """Input schema for listing accounts by buying stage."""

    model_config = {"extra": "forbid"}

    stage: Optional[BuyingStage] = Field(
        default=None,
        description="Filter by buying stage: awareness, consideration, decision, or purchase",
    )

    limit: int = Field(
        default=50,
        description="Maximum number of accounts to return",
        ge=1,
        le=500,
    )


class CheckSegmentMembershipInput(BaseModel):
    """Input schema for checking segment membership for an account."""

    model_config = {"extra": "forbid"}

    domain: str = Field(
        ...,
        description="The company domain to check segment membership for",
        min_length=3,
        max_length=253,
    )

    @field_validator("domain")
    @classmethod
    def validate_domain(cls, v: str) -> str:
        """Validate domain format."""
        if not v or v.isspace():
            raise ValueError("Domain cannot be empty or whitespace")
        stripped = v.strip().lower()
        if stripped.startswith("http://") or stripped.startswith("https://"):
            raise ValueError("Domain should not include protocol prefix")
        return stripped


class ListSegmentsInput(BaseModel):
    """Input schema for listing marketing segments."""

    model_config = {"extra": "forbid"}

    limit: int = Field(
        default=50,
        description="Maximum number of segments to return",
        ge=1,
        le=500,
    )


class ListIntentTopicsInput(BaseModel):
    """Input schema for listing intent topics."""

    model_config = {"extra": "forbid"}

    limit: int = Field(
        default=50,
        description="Maximum number of intent topics to return",
        ge=1,
        le=500,
    )
