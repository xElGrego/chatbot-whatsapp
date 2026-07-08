class DomainError(Exception):
    """Base for all domain errors."""


class DomainValidationError(DomainError):
    """A value object or entity received an invalid value."""


class InvalidStateTransitionError(DomainError):
    """The FSM received a transition that is not allowed from the current state."""


class ConversationNotFoundError(DomainError):
    """No active conversation found for the given phone number."""


class UserAlreadyExistsError(DomainError):
    """A registered user with the same national ID already exists."""
