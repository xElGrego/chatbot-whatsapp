import re
from dataclasses import dataclass

from app.domain.exceptions import DomainValidationError

# Cédula ecuatoriana: exactamente 10 dígitos.
_CEDULA_RE = re.compile(r"^\d{10}$")


@dataclass(frozen=True)
class NationalId:
    value: str

    def __post_init__(self) -> None:
        cleaned = self.value.strip()
        if not _CEDULA_RE.match(cleaned):
            raise DomainValidationError(
                f"Número de identificación inválido: '{self.value}'. Debe tener exactamente 10 dígitos."
            )
        object.__setattr__(self, "value", cleaned)

    def __str__(self) -> str:
        return self.value
