from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, List, Dict, Any

class ProductBase(BaseModel):
    sku: str
    name: str
    brand: str
    color: Optional[str] = None
    size: Optional[str] = None
    mrp: float = Field(..., gt=0)
    price: float = Field(..., gt=0)
    quantity: int = Field(..., ge=0)

class ProductCreate(ProductBase):
    @model_validator(mode='after')
    def price_less_than_mrp(self):
        if self.price > self.mrp:
            raise ValueError('Price cannot be greater than MRP')
        return self
    
    @field_validator('sku', 'name', 'brand', 'color', 'size', mode='before')
    @classmethod
    def clean_strings(cls, v):
        if v is None:
            return None
        return str(v).strip() if str(v).strip() else None

class Product(ProductBase):
    class Config:
        from_attributes = True

class FailedEntry(BaseModel):
    row: int
    data: Dict[str, Any]
    error: str

class UploadResponse(BaseModel):
    stored: int
    failed: List[FailedEntry]

