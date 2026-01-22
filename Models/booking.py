from sqlalchemy import Column, Integer, ForeignKey
from Database.data import Base

class Booking(Base):
    __tablename__ = "bookings"

    booking_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"))
    train_id = Column(Integer, ForeignKey("trains.train_id"))
    guide_id = Column(Integer, ForeignKey("guides.guide_id"))
    seats_booked = Column(Integer)
    