from sqlalchemy import Column, Float, Integer, String
from database import Base

class Product(Base):
    __tablename__ = "products"

    sku = Column(String, primary_key=True, index=True)
    name = Column(String, index=True)
    brand = Column(String, index=True)
    color = Column(String, nullable=True)
    size = Column(String, nullable=True)
    mrp = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)

