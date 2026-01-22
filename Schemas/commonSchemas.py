from pydantic import BaseModel
from typing import Optional

class ChangePassword(BaseModel):
    old_password: str
    new_password: str
    class Config:
        orm_mode = True

class SendOTP(BaseModel):
    email: str

class VerifyOTP(BaseModel):
    email: str
    otp: str

class ResetPassword(BaseModel):
    email: str
    otp: str
    new_password: str

class LoginSchema(BaseModel):
    name: str
    email: str
    phone_number: int
    city: str 
    address: str | None = None
    password: str

    class Config:
        orm_mode = True


class ResponseSchema(BaseModel):
    customer_id: int
    name: str
    email: str
    phone_number: int
    city : Optional[str]
    address: Optional[str]

    class Config:
        orm_mode = True

class PasswordSchema(BaseModel):
    customer_id: int
    password: str
    
class trainSchema(BaseModel):
    train_id: int
    name: str
    ticket_price: int
    departure_city: str
    arrival_city: str
    departure_time: str
    arrival_time: str
    duration: str
    seats_available: int

    class Config:
        orm_mode = True

class BookingSchema(BaseModel):
    customer_id: int
    train_id: int
    seats_booked: int

    class Config:
        orm_mode = True