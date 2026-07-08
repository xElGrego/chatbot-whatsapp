from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from app.domain.entities.conversation import Conversation
from app.domain.value_objects.phone_number import PhoneNumber


class IConversationRepository(ABC):

    @abstractmethod
    async def find_active_by_phone(self, phone: PhoneNumber) -> Optional[Conversation]:
        """Retorna la conversación activa (no COMPLETED) del número, o None."""

    @abstractmethod
    async def find_by_id(self, conversation_id: UUID) -> Optional[Conversation]:
        """Retorna la conversación por su UUID, o None."""

    @abstractmethod
    async def save(self, conversation: Conversation) -> None:
        """Inserta o actualiza la conversación."""
