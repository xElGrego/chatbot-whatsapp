from dataclasses import dataclass

from app.domain.exceptions import DomainValidationError

_MIN_LEN = 2
_MAX_LEN = 100


@dataclass(frozen=True)
class FullName:
    value: str

    def __post_init__(self) -> None:
        cleaned = " ".join(self.value.split())  # normalize whitespace
        if not (_MIN_LEN <= len(cleaned) <= _MAX_LEN):
            raise DomainValidationError(
                f"Nombre inválido: debe tener entre {_MIN_LEN} y {_MAX_LEN} caracteres."
            )
        object.__setattr__(self, "value", cleaned)

    def __str__(self) -> str:
        return self.value
