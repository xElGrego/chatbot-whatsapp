from fastapi import APIRouter, HTTPException

from app.domain.entities.registered_user import RegisteredUser
from app.domain.entities.registration_draft import RegistrationDraft
from app.domain.exceptions import DomainValidationError
from app.domain.value_objects.email import Email
from app.domain.value_objects.full_name import FullName
from app.domain.value_objects.national_id import NationalId
from app.domain.value_objects.phone_number import PhoneNumber
from app.api.schemas.user import UserCreateRequest, UserResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserResponse, status_code=201)
async def create_user(payload: UserCreateRequest) -> UserResponse:
    """
    Registra un usuario validando los datos mediante los Value Objects del dominio.
    (Demo sin persistencia — Fase 4 conectará el repositorio real.)
    """
    try:
        draft = RegistrationDraft(
            national_id=NationalId(payload.national_id),
            full_name=FullName(payload.full_name),
            email=Email(payload.email),
            phone=PhoneNumber(payload.phone),
        )
        whatsapp_phone = PhoneNumber(payload.phone)
        user = RegisteredUser.from_draft(draft, whatsapp_phone)
    except DomainValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return UserResponse(
        id=user.id,
        national_id=str(user.national_id),
        full_name=str(user.full_name),
        email=str(user.email),
        phone=str(user.phone),
        registered_at=user.registered_at,
    )
