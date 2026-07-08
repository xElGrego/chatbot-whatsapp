from typing import Annotated

from fastapi import Depends

from app.core.container import container
from app.domain.ports.repositories.conversation_repository import IConversationRepository
from app.domain.ports.repositories.user_repository import IUserRepository
from app.domain.ports.services.messaging_service import IMessagingService

IConversationRepo = Annotated[IConversationRepository, Depends(container.conversation_repository)]
IUserRepo = Annotated[IUserRepository, Depends(container.user_repository)]
IWhatsAppService = Annotated[IMessagingService, Depends(container.messaging_service)]
