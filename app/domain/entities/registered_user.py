from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID, uuid4

from app.domain.entities.registration_draft import RegistrationDraft
from app.domain.exceptions import DomainValidationError
from app.domain.value_objects.email import Email
from app.domain.value_objects.full_name import FullName
from app.domain.value_objects.national_id import NationalId
from app.domain.value_objects.phone_number import PhoneNumber


@dataclass
class RegisteredUser:
    id: UUID
    national_id: NationalId
    full_name: FullName
    email: Email
    phone: PhoneNumber
    whatsapp_phone: PhoneNumber
    registered_at: datetime

    @classmethod
    def from_draft(cls, draft: RegistrationDraft, whatsapp_phone: PhoneNumber) -> RegisteredUser:
        if not draft.is_complete():
            raise DomainValidationError("El borrador de registro está incompleto.")
        return cls(
            id=uuid4(),
            national_id=draft.national_id,  # type: ignore[arg-type]
            full_name=draft.full_name,  # type: ignore[arg-type]
            email=draft.email,  # type: ignore[arg-type]
            phone=draft.phone,  # type: ignore[arg-type]
            whatsapp_phone=whatsapp_phone,
            registered_at=datetime.now(timezone.utc),
        )
