from app.core.config import get_app_settings
from app.core.settings.base import BaseAppSettings
from app.domain.ports.repositories.conversation_repository import IConversationRepository
from app.domain.ports.repositories.user_repository import IUserRepository
from app.domain.ports.services.messaging_service import IMessagingService


class Container:
    def __init__(self, settings: BaseAppSettings) -> None:
        self._settings = settings

    def conversation_repository(self) -> IConversationRepository:
        # TODO: wire app.infrastructure.persistence.repositories.conversation.ConversationRepository
        raise NotImplementedError

    def user_repository(self) -> IUserRepository:
        # TODO: wire app.infrastructure.persistence.repositories.user.UserRepository
        raise NotImplementedError

    def messaging_service(self) -> IMessagingService:
        # TODO: wire app.infrastructure.messaging.whatsapp_adapter.WhatsAppAdapter
        raise NotImplementedError


container = Container(settings=get_app_settings())
