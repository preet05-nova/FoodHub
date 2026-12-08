from pydantic import BaseModel, EmailStr, Field, ConfigDict


class CustomerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    phone_number: str = Field(
    pattern=r"^[6-9]\d{9}$"
)



class CustomerResponse(BaseModel):
    customer_id: int
    name: str
    email: EmailStr
    is_active: bool
    phone_number: str | None

    model_config = ConfigDict(from_attributes=True)

class CustomerLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"