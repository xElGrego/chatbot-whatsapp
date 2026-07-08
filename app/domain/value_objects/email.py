import re
from dataclasses import dataclass

from app.domain.exceptions import DomainValidationError

_EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")


@dataclass(frozen=True)
class Email:
    value: str

    def __post_init__(self) -> None:
        cleaned = self.value.strip().lower()
        if not _EMAIL_RE.match(cleaned):
            raise DomainValidationError(f"Correo electrónico inválido: '{self.value}'")
        object.__setattr__(self, "value", cleaned)

    def __str__(self) -> str:
        return self.value
