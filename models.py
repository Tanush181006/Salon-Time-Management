from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    mobile = Column(String, unique=True)
    role = Column(String)
    otp = Column(String)
    verified = Column(Boolean, default=False)

class Shop(Base):
    __tablename__ = 'shops'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    name = Column(String)
    location = Column(String)
    description = Column(String)

class BookingQueue(Base):
    __tablename__ = 'queue'
    id = Column(Integer, primary_key=True)
    shop_id = Column(Integer, ForeignKey('shops.id'))
    customer_id = Column(Integer, ForeignKey('users.id'))
    status = Column(String, default="waiting")
