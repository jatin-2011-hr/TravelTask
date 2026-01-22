from Database.data import Base, engine, SessionLocal, app
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from Models.customer import Customer
from Models.Guide import Guide
from Models.booking import Booking
from fastapi import Depends,HTTPException
from Schemas.commonSchemas import ChangePassword, SendOTP, VerifyOTP, ResetPassword, LoginSchema, ResponseSchema, PasswordSchema, trainSchema, BookingSchema
from Models.train import Train
import random

def generate_otp():
    return str(random.randint(100000, 999999))


@app.on_event("startup")
def on_start(): 
    Base.metadata.create_all(bind=engine) 

def get_db():
     db: Session = SessionLocal()
     try:
        yield db 
     finally:
        db.close()

pwd_context = CryptContext(schemes=["argon2", "bcrypt"])

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

# add customer
@app.post("/customer", response_model=ResponseSchema)
def create_customer(customer: LoginSchema, db: Session = Depends(get_db)):

    existing = db.query(Customer).filter(Customer.email == customer.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Customer with this email already exists.") 

    new_customer = Customer(
        name=customer.name,
        email=customer.email,
        phone_number=customer.phone_number,
        city=customer.city,
        address=customer.address,
        password=hash_password(customer.password)
    )

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)
    return new_customer

# login customer
@app.post("/customer", response_model=ResponseSchema)
def get_customer_by_credentials(data: PasswordSchema, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == data.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found.")

    if not verify_password(data.password, customer.password):
        raise HTTPException(status_code=400, detail="Invalid password.")

    return customer 

# change customer password
@app.put("/customer/change-password/{customer_id}") 
def change_customer_password(customer_id: int, data: ChangePassword, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="customer not found.")

    if not verify_password(data.old_password, customer.password):
        raise HTTPException(status_code=400, detail="old password is incorrect.")

    customer.password = hash_password(data.new_password)
    db.commit()
    db.refresh(customer)
    return {"detail": "Password updated successfully."}

# delete customer
@app.delete("/customer/{customer_id}")
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found.")

    db.delete(customer)
    db.commit()

    return {"detail": "Customer deleted successfully."}

# update customer
@app.put("/customer/update/{customer_id}")
def update_customer(customer_id: int, data: LoginSchema, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found.")

    customer.name = data.name
    customer.email = data.email
    customer.phone_number = data.phone_number
    customer.city = data.city
    customer.address = data.address

    db.commit()
    db.refresh(customer)
    return {"detail": "Customer updated successfully.", "customer": customer}

# send OTP to customer email
@app.post("/customer/send-otp")
def send_customer_otp(data: SendOTP, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.email == data.email).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found.")

    customer.otp = generate_otp()
    db.commit()

    print("Customer OTP:", customer.otp)

    return {"detail": "OTP sent successfully."}

# verify customer OTP
@app.post("/customer/verify-otp")
def verify_customer_otp(data: VerifyOTP, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.email == data.email).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found.")
    if customer.otp != data.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP.")
    return {"detail": "OTP verified successfully."}

# reset customer password
@app.post("/customer/reset-password")
def reset_customer_password(data: ResetPassword, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.email == data.email).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found.")
    if customer.otp != data.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP.")
    customer.password = hash_password(data.new_password)
    customer.otp = None
    db.commit()
    return {"detail": "Password reset successfully."}

# ---------------------------------- Guide APIs ---------------------------------- #

# add guide
@app.post("/guide", response_model=ResponseSchema)
def create_guide(guide: LoginSchema, db: Session = Depends(get_db)):
    existing = db.query(Guide).filter(Guide.email == guide.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Guide with this email already exists.") 

    new_guide = Guide(
        name=guide.name,
        email=guide.email,
        phone_number=guide.phone_number,
        city=guide.city,
        address=guide.address,
        password=hash_password(guide.password)
    )

    db.add(new_guide)
    db.commit()
    db.refresh(new_guide)
    return new_guide

# get all guides
@app.get("/guides", response_model=list[ResponseSchema])
def get_guides(db: Session = Depends(get_db)):
    guides = db.query(Guide).all()
    return guides

# get guide by id
@app.get("/guide/{guide_id}", response_model=ResponseSchema)
def get_guide(guide_id: int, db: Session = Depends(get_db)):

    guide = db.query(Guide).filter(Guide.guide_id == guide_id).first()

    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found.")

    return guide

# login guide
@app.post("/guide/login", response_model=ResponseSchema)
def login_guide(data: PasswordSchema, db: Session = Depends(get_db)):
    guide = db.query(Guide).filter(Guide.email == data.email).first()
    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found.")

    if not verify_password(data.password, guide.password):
        raise HTTPException(status_code=400, detail="Invalid password.")

    return guide

# change guide password
@app.put("/guide/change-password/{guide_id}")
def change_guide_password(guide_id: int, data: ChangePassword, db: Session = Depends(get_db)):
    guide = db.query(Guide).filter(Guide.guide_id == guide_id).first()
    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found.")

    if not verify_password(data.old_password, guide.password):
        raise HTTPException(status_code=400, detail="old password is incorrect.")

    guide.password = hash_password(data.new_password)
    db.commit()
    db.refresh(guide)
    return {"detail": "Password updated successfully."}

# delete guide
@app.delete("/guide/{guide_id}")
def delete_guide(guide_id: int, db: Session = Depends(get_db)):
    guide = db.query(Guide).filter(Guide.guide_id == guide_id).first()

    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found.")

    db.delete(guide)
    db.commit()

    return {"detail": "Guide deleted successfully."}

# update guide
@app.put("/guide/update/{guide_id}")
def update_guide(guide_id: int, data: LoginSchema, db: Session = Depends(get_db)):
    guide = db.query(Guide).filter(Guide.guide_id == guide_id).first()

    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found.")

    guide.name = data.name
    guide.email = data.email
    guide.phone_number = data.phone_number
    guide.city = data.city
    guide.address = data.address

    db.commit()
    db.refresh(guide)
    return {"detail": "Guide updated successfully.", "guide": guide}

# send OTP to guide email
@app.post("/guide/send-otp")
def send_guide_otp(data: SendOTP, db: Session = Depends(get_db)):
    guide = db.query(Guide).filter(Guide.email == data.email).first()

    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found.")

    guide.otp = generate_otp()
    db.commit()

    print("Guide OTP:", guide.otp)

    return {"detail": "OTP sent successfully."}

# verify guide OTP
@app.post("/guide/verify-otp")
def verify_guide_otp(data: VerifyOTP, db: Session = Depends(get_db)):
    guide = db.query(Guide).filter(Guide.email == data.email).first()
    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found.")
    if guide.otp != data.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP.")
    return {"detail": "OTP verified successfully."}

# reset guide password
@app.post("/guide/reset-password")
def reset_guide_password(data: ResetPassword, db: Session = Depends(get_db)):
    guide = db.query(Guide).filter(Guide.email == data.email).first()
    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found.")
    if guide.otp != data.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP.")
    guide.password = hash_password(data.new_password)
    guide.otp = None
    db.commit()
    return {"detail": "Password reset successfully."}

# ---------------------------------- Train APIs ---------------------------------- #

# add train
@app.post("/train", response_model=trainSchema)
def create_train(train: trainSchema, db: Session = Depends(get_db)):
    new_train = Train(
        name=train.name,
        ticket_price=train.ticket_price,
        departure_city=train.departure_city,
        arrival_city=train.arrival_city,
        departure_time=train.departure_time,
        arrival_time=train.arrival_time,
        duration=train.duration,
        seats_available=train.seats_available
    )

    db.add(new_train)
    db.commit()
    db.refresh(new_train)
    return new_train

# get all trains
@app.get("/trains", response_model=list[trainSchema])
def get_trains(db: Session = Depends(get_db)):
    trains = db.query(Train).all()
    return trains

# get train by id
@app.get("/train/{train_id}", response_model=trainSchema)
def get_train(train_id: int, db: Session = Depends(get_db)):

    train = db.query(Train).filter(Train.train_id == train_id).first()

    if not train:
        raise HTTPException(status_code=404, detail="Train not found.")

    return train

# get trains by departure and arrival city
@app.get("/trains/search/", response_model=list[trainSchema])
def search_trains(departure_city: str, arrival_city: str, db: Session = Depends(get_db)):
    trains = db.query(Train).filter(Train.departure_city == departure_city,Train.arrival_city == arrival_city).all()
    if not trains:
        raise HTTPException(status_code=404, detail="No trains found for the given route.")
    return trains

# book train
@app.post("/customer/book-train", response_model=BookingSchema)
def book_train(data: BookingSchema, db: Session = Depends(get_db)):

    customer = db.query(Customer).filter(Customer.customer_id == data.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found.")

    train = db.query(Train).filter(Train.train_id == data.train_id).first()
    if not train:
        raise HTTPException(status_code=404, detail="Train not found.")

    if train.seats_available < data.seats_booked:
        raise HTTPException(status_code=400, detail="Not enough seats available.")

    train.seats_available -= data.seats_booked

    new_booking = Booking(customer_id=data.customer_id,train_id=data.train_id,seats_booked=data.seats_booked)

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    return new_booking

# get bookings of a customer
@app.get("/customer/{customer_id}", response_model=list[BookingSchema])
def get_customer_bookings(customer_id: int, db: Session = Depends(get_db)):

    bookings = db.query(Booking).filter(Booking.customer_id == customer_id).all()

    if not bookings:
        raise HTTPException(status_code=404, detail="No bookings found for this customer.")

    return bookings

# cancel booking
@app.delete("/customer/cancel-booking/{booking_id}")
def cancel_booking(booking_id: int, db: Session = Depends(get_db)):

    booking = db.query(Booking).filter(Booking.booking_id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found.")

    train = db.query(Train).filter(Train.train_id == booking.train_id).first()
    train.seats_available += booking.seats_booked

    db.delete(booking)
    db.commit()

    return {"detail": "Booking cancelled successfully."}


# customer book guide
@app.post("/customer/book-guide", response_model=BookingSchema)
def book_guide(data: BookingSchema, db: Session = Depends(get_db)):

    customer = db.query(Customer).filter(Customer.customer_id == data.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found.")

    guide = db.query(Guide).filter(Guide.guide_id == data.guide_id).first()
    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found.")

    new_booking = Booking(customer_id=data.customer_id,guide_id=data.guide_id)

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    return new_booking