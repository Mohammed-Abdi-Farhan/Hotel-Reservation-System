from pydantic import BaseModel, EmailStr
from datetime import date

class RegisterRequest(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class BookingRequest(BaseModel):
    email: str
    property_id: int
    room_number: str
    check_in: date
    check_out: date
    amount: float

class UpdateBookingRequest(BaseModel):
    reservation_id: int
    new_check_in: date
    new_check_out: date

class PaymentRequest(BaseModel):
    reservation_id: int
    amount: float
    method: str