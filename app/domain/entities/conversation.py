from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from app.domain.entities.registration_draft import RegistrationDraft
from app.domain.exceptions import InvalidStateTransitionError
from app.domain.value_objects.conversation_state import ConversationState
from app.domain.value_objects.phone_number import PhoneNumber

# Valid transitions: maps current state → set of allowed next states.
_ALLOWED_TRANSITIONS: dict[ConversationState, set[ConversationState]] = {
    ConversationState.INIT: {ConversationState.WAITING_ID},
    ConversationState.WAITING_ID: {ConversationState.WAITING_NAME},
    ConversationState.WAITING_NAME: {ConversationState.WAITING_EMAIL},
    ConversationState.WAITING_EMAIL: {ConversationState.WAITING_PHONE},
    ConversationState.WAITING_PHONE: {ConversationState.WAITING_CONFIRMATION},
    ConversationState.WAITING_CONFIRMATION: {
        ConversationState.COMPLETED,
        ConversationState.WAITING_ID,  # "Corregir" reinicia la captura
    },
    ConversationState.COMPLETED: {ConversationState.WAITING_ID},  # nueva sesión
}


@dataclass
class Conversation:
    id: UUID
    whatsapp_phone: PhoneNumber
    state: ConversationState
    draft: RegistrationDraft
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(cls, whatsapp_phone: PhoneNumber) -> Conversation:
        now = datetime.now(timezone.utc)
        return cls(
            id=uuid4(),
            whatsapp_phone=whatsapp_phone,
            state=ConversationState.INIT,
            draft=RegistrationDraft(),
            created_at=now,
            updated_at=now,
        )

    def transition_to(self, new_state: ConversationState) -> None:
        allowed = _ALLOWED_TRANSITIONS.get(self.state, set())
        if new_state not in allowed:
            raise InvalidStateTransitionError(
                f"Transición inválida: {self.state} → {new_state}"
            )
        self.state = new_state
        self.updated_at = datetime.now(timezone.utc)

    def reset_draft(self) -> None:
        self.draft = RegistrationDraft()
        self.updated_at = datetime.now(timezone.utc)
