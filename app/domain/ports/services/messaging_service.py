from abc import ABC, abstractmethod

from app.domain.value_objects.phone_number import PhoneNumber


class IMessagingService(ABC):

    @abstractmethod
    async def send_text(self, to: PhoneNumber, text: str) -> None:
        """Envía un mensaje de texto plano al número de WhatsApp indicado."""

    @abstractmethod
    async def send_buttons(
        self,
        to: PhoneNumber,
        body: str,
        buttons: list[tuple[str, str]],
    ) -> None:
        """
        Envía un mensaje con botones interactivos.
        buttons: lista de (id, label), máximo 3 por limitación de WhatsApp.
        """
