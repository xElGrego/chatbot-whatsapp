from abc import ABC, abstractmethod
from typing import Optional

from app.domain.entities.registered_user import RegisteredUser
from app.domain.value_objects.national_id import NationalId


class IUserRepository(ABC):

    @abstractmethod
    async def save(self, user: RegisteredUser) -> None:
        """Persiste un usuario recién registrado."""

    @abstractmethod
    async def find_by_national_id(self, national_id: NationalId) -> Optional[RegisteredUser]:
        """Retorna el usuario con esa cédula, o None si no existe."""

    @abstractmethod
    async def exists_by_national_id(self, national_id: NationalId) -> bool:
        """Verificación rápida de duplicados antes de crear."""
