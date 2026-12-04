from datetime import date
from pydantic import BaseModel, EmailStr, Field, field_validator


class StudentCreate(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    email: EmailStr
    birth_date: date | None = None
    group_name: str = Field(..., min_length=1, max_length=20)

    @field_validator("first_name", "last_name", "group_name")
    @classmethod
    def check_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Bo'sh matn mumkin emas")
        return v.strip()

    @field_validator("birth_date")
    @classmethod
    def check_birth_date(cls, v: date | None) -> date | None:
        if v is not None and v > date.today():
            raise ValueError("Kelajakdagi sana mumkin emas")
        return v


class StudentUpdate(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    email: EmailStr
    birth_date: date | None = None
    group_name: str = Field(..., min_length=1, max_length=20)

    @field_validator("first_name", "last_name", "group_name")
    @classmethod
    def check_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Bo'sh matn mumkin emas")
        return v.strip()

    @field_validator("birth_date")
    @classmethod
    def check_birth_date(cls, v: date | None) -> date | None:
        if v is not None and v > date.today():
            raise ValueError("Kelajakdagi sana mumkin emas")
        return v


class StudentResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str
    birth_date: date | None
    group_name: str
    created_at: object

    class Config:
        from_attributes = True