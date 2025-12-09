from __future__ import annotations
"""
Credentials store interface for external service integrations.
Stub implementation - real implementation deferred until OAuth integrations are needed.
"""

from abc import ABC, abstractmethod
from typing import Optional
from pydantic import BaseModel
from datetime import datetime


class TokenData(BaseModel):
    """OAuth token data for external services."""
    access_token: str
    refresh_token: Optional[str] = None
    expires_at: Optional[datetime] = None
    scopes: list[str] = []


class CredentialsStore(ABC):
    """
    Abstract interface for storing and retrieving user credentials.

    This interface separates Zep (global API key) from OAuth integrations
    (per-user tokens for Gmail, Calendar, Outlook, Notion, etc.)
    """

    @abstractmethod
    async def get_token(self, user_id: str, service: str) -> Optional[TokenData]:
        """
        Get OAuth token for a service.

        Args:
            user_id: The user's unique identifier
            service: Service name (e.g., "gmail", "calendar", "outlook", "notion")

        Returns:
            TokenData if connected, None if not connected
        """
        pass

    @abstractmethod
    async def store_token(self, user_id: str, service: str, token: TokenData) -> None:
        """
        Store OAuth token for a service.

        Args:
            user_id: The user's unique identifier
            service: Service name
            token: The token data to store
        """
        pass

    @abstractmethod
    async def delete_token(self, user_id: str, service: str) -> None:
        """
        Delete OAuth token (disconnect service).

        Args:
            user_id: The user's unique identifier
            service: Service name to disconnect
        """
        pass

    @abstractmethod
    async def list_connected_services(self, user_id: str) -> list[str]:
        """
        List all services connected for a user.

        Args:
            user_id: The user's unique identifier

        Returns:
            List of connected service names
        """
        pass


class StubCredentialsStore(CredentialsStore):
    """
    Stub implementation that returns no connections.
    Used until real OAuth integrations are implemented.
    """

    async def get_token(self, user_id: str, service: str) -> Optional[TokenData]:
        return None

    async def store_token(self, user_id: str, service: str, token: TokenData) -> None:
        raise NotImplementedError("Credentials storage not yet implemented")

    async def delete_token(self, user_id: str, service: str) -> None:
        raise NotImplementedError("Credentials storage not yet implemented")

    async def list_connected_services(self, user_id: str) -> list[str]:
        return []


# Default credentials store instance
_credentials_store: Optional[CredentialsStore] = None


def get_credentials_store() -> CredentialsStore:
    """Get the credentials store instance."""
    global _credentials_store
    if _credentials_store is None:
        _credentials_store = StubCredentialsStore()
    return _credentials_store
