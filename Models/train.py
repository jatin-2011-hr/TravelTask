from sqlalchemy import Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import relationship
from Database.data import Base

class Train(Base):
    __tablename__ = 'train'

    train_id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    ticket_price = Column(Integer, nullable=False)
    departure_city = Column(String(100), nullable=False)
    arrival_city = Column(String(100), nullable=False)
    departure_time = Column(String(50), nullable=False)
    arrival_time = Column(String(50), nullable=False)
    duration = Column(String(50), nullable=False)
    seats_available = Column(Integer, nullable=False)
    bookings = relationship("Booking", back_populates="train")
    guides = relationship("Guide", back_populates="trains")
    customers = relationship("Customer", back_populates="trains")