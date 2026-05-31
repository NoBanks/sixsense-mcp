"""6sense MCP Server - Async HTTP client for 6sense REST API."""

from __future__ import annotations

import os
from typing import Any

import httpx


class SixsenseAPIError(Exception):
    """Exception raised when 6sense API returns an error response."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(f"6sense API error ({status_code}): {message}")


class SixsenseClient:
    """Async client for 6sense Revenue Intelligence REST API."""

    def __init__(
        self,
        api_key: str | None = None,
        api_base: str | None = None,
        timeout: float = 60.0,
    ) -> None:
        """Initialize the 6sense API client.

        Args:
            api_key: 6sense API key. Defaults to SIXSENSE_API_KEY env var.
            api_base: Base URL for API. Defaults to SIXSENSE_API_BASE env var
                or https://api.6sense.com.
            timeout: Request timeout in seconds. Defaults to 60.0.
        """
        self.api_key = api_key or os.environ.get("SIXSENSE_API_KEY", "")
        self.api_base = api_base or os.environ.get(
            "SIXSENSE_API_BASE", "https://api.6sense.com"
        )
        self.timeout = timeout
        self._client: httpx.AsyncClient | None = None

    def _get_client(self) -> httpx.AsyncClient:
        """Get or create the HTTP client."""
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.api_base,
                timeout=httpx.Timeout(self.timeout),
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
            )
        return self._client

    async def close(self) -> None:
        """Close the HTTP client."""
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Make an HTTP request to the 6sense API.

        Args:
            method: HTTP method (GET, POST, etc.).
            path: API endpoint path.
            **kwargs: Additional arguments to pass to httpx request.

        Returns:
            JSON response as dictionary.

        Raises:
            SixsenseAPIError: If the API returns an error status code.
        """
        client = self._get_client()
        response = await client.request(method, path, **kwargs)

        if response.status_code >= 400:
            try:
                error_body = response.json()
                error_message = error_body.get(
                    "message", error_body.get("error", str(response.text))
                )
            except Exception:
                error_message = response.text or "Unknown error"

            raise SixsenseAPIError(response.status_code, error_message)

        return response.json()

    async def identify_visitor(self, ip_address: str) -> dict[str, Any]:
        """Identify the company behind an anonymous website visitor by IP.

        Args:
            ip_address: The IP address to look up.

        Returns:
            Company identification data for the IP.
        """
        return await self._request("POST", "/identify", json={"ip_address": ip_address})

    async def enrich_account(self, domain: str) -> dict[str, Any]:
        """Get detailed firmographics and technographics for a company.

        Args:
            domain: The company domain to enrich.

        Returns:
            Account enrichment data including firmographics and technographics.
        """
        return await self._request("GET", f"/accounts/{domain}/enrich")

    async def enrich_email(self, email: str) -> dict[str, Any]:
        """Get detailed firmographics and technographics by email domain.

        Args:
            email: The email address to enrich.

        Returns:
            Account enrichment data based on email domain.
        """
        return await self._request("GET", f"/emails/{email}/enrich")

    async def get_intent_score(self, domain: str) -> dict[str, Any]:
        """Get AI-driven intent score for a target account.

        Args:
            domain: The company domain to get intent score for.

        Returns:
            Intent score data (0-100 scale).
        """
        return await self._request("GET", f"/accounts/{domain}/intent")

    async def list_buying_stage_accounts(
        self,
        stage: str | None = None,
        limit: int = 50,
    ) -> dict[str, Any]:
        """List accounts in a specific buying stage.

        Args:
            stage: Buying stage filter ('awareness', 'consideration',
                'decision', 'purchase').
            limit: Maximum number of accounts to return.

        Returns:
            List of accounts in the specified buying stage.
        """
        params: dict[str, Any] = {"limit": limit}
        if stage:
            params["stage"] = stage
        return await self._request("GET", "/accounts/buying-stages", params=params)

    async def check_segment_membership(self, domain: str) -> dict[str, Any]:
        """Check which marketing segments an account belongs to.

        Args:
            domain: The company domain to check.

        Returns:
            List of segments the account belongs to.
        """
        return await self._request("GET", f"/accounts/{domain}/segments")

    async def list_segments(self, limit: int = 50) -> dict[str, Any]:
        """List marketing segments configured in 6sense.

        Args:
            limit: Maximum number of segments to return.

        Returns:
            List of marketing segments.
        """
        return await self._request("GET", "/segments", params={"limit": limit})

    async def list_intent_topics(self, limit: int = 50) -> dict[str, Any]:
        """List intent topics tracked by 6sense.

        Args:
            limit: Maximum number of topics to return.

        Returns:
            List of intent topics.
        """
        return await self._request("GET", "/intent-topics", params={"limit": limit})

    async def __aenter__(self) -> "SixsenseClient":
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit."""
        await self.close()
