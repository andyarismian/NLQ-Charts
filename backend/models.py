from sqlalchemy import Column, Integer, String, Float, Date
from database import Base

class Sales(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    month = Column(String, index=True) # Keep for simplicity or derive from date
    date = Column(Date)
    product = Column(String, index=True)
    revenue = Column(Float)
    units_sold = Column(Integer)
    location = Column(String, index=True)
    buyer_name = Column(String, index=True)
