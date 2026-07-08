from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class UserCreateRequest(BaseModel):
    national_id: str = Field(..., examples=["0912345678"])
    full_name: str = Field(..., examples=["Juan Pérez"])
    email: str = Field(..., examples=["juan@gmail.com"])
    phone: str = Field(..., examples=["0999999999"])


class UserResponse(BaseModel):
    id: UUID
    national_id: str
    full_name: str
    email: str
    phone: str
    registered_at: datetime
