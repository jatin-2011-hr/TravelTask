from sqlalchemy import Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import relationship
from Database.data import Base

class Guide(Base):
    __tablename__ = 'guide'

    guide_id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    email = Column(String, unique=True, nullable=False)
    phone_number = Column(String(30), nullable=False)
    city = Column(String(30), nullable = True)
    address = Column(String, nullable=True)
    password = Column(String(100), nullable=False)
    otp = Column(String(6), nullable=True)
    bookings = relationship("Booking", back_populates="guide")
    