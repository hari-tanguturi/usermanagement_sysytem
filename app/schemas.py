from pydantic import BaseModel, EmailStr, Field, validator, ConfigDict
from typing import Optional

class UserCreate(BaseModel):
    first_name: str = Field(..., min_length=2)
    last_name: str = Field(..., min_length=2)
    email: EmailStr
    mobile_number: str = Field(..., pattern=r"^\d{10}$")
    password: str = Field(..., min_length=6)
    role: str

    @validator("role")
    def validate_role(cls, v):
        if v not in ["ADMIN", "USER"]:
            raise ValueError("Role must be ADMIN or USER")
        return v

class UserLogin(BaseModel):
    mobile_number: str
    password: str

class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    mobile_number: str
    role: str
    status: str
    
    # Pydantic v2 configuration
    model_config = ConfigDict(from_attributes=True)
    # Pydantic v1 fallback (if needed, but using v2 style primarily or both)
    # class Config:
    #     orm_mode = True
