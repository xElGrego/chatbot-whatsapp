from dataclasses import dataclass, field
from typing import Optional

from app.domain.value_objects.email import Email
from app.domain.value_objects.full_name import FullName
from app.domain.value_objects.national_id import NationalId
from app.domain.value_objects.phone_number import PhoneNumber


@dataclass
class RegistrationDraft:
    """
    Datos recopilados paso a paso durante el flujo de registro.
    Se embebe dentro de Conversation y se descarta cuando el usuario confirma.
    """

    national_id: Optional[NationalId] = field(default=None)
    full_name: Optional[FullName] = field(default=None)
    email: Optional[Email] = field(default=None)
    phone: Optional[PhoneNumber] = field(default=None)

    def is_complete(self) -> bool:
        return all([self.national_id, self.full_name, self.email, self.phone])

    def summary(self) -> str:
        return (
            f"Identificación: {self.national_id}\n"
            f"Nombre: {self.full_name}\n"
            f"Correo: {self.email}\n"
            f"Celular: {self.phone}"
        )
