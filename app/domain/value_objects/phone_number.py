import re
from dataclasses import dataclass

from app.domain.exceptions import DomainValidationError

# Acepta E.164 con + opcional (ej: +593999999999) O formato local ecuatoriano (ej: 0999999999).
_PHONE_RE = re.compile(r"^(\+?[1-9]\d{7,14}|0\d{9})$")


@dataclass(frozen=True)
class PhoneNumber:
    value: str

    def __post_init__(self) -> None:
        cleaned = self.value.strip().replace(" ", "").replace("-", "")
        if not _PHONE_RE.match(cleaned):
            raise DomainValidationError(f"Número de teléfono inválido: '{self.value}'")
        object.__setattr__(self, "value", cleaned)

    def __str__(self) -> str:
        return self.value
