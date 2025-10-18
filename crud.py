
from sqlalchemy.orm import Session
from typing import Optional
import models
import schemas

def create_product(db: Session, product: schemas.ProductCreate):
    """
    Creates a new product record in the database.
    If a product with the same SKU already exists, it will be updated.
    """
    db_product = db.query(models.Product).filter(models.Product.sku == product.sku).first()
    if db_product:
        for key, value in product.model_dump().items():
            setattr(db_product, key, value)
    else:
        db_product = models.Product(**product.model_dump())
        db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def get_products(db: Session, skip: int = 0, limit: int = 100):
    """
    Retrieves a list of products with pagination.
    """
    return db.query(models.Product).offset(skip).limit(limit).all()

def search_products(
    db: Session,
    brand: Optional[str],
    color: Optional[str],
    minPrice: Optional[float],
    maxPrice: Optional[float]
):
    """
    Searches products based on filters.
    """
    query = db.query(models.Product)
    
    if brand:
        query = query.filter(models.Product.brand.ilike(f"%{brand}%"))
    if color:
        query = query.filter(models.Product.color.ilike(f"%{color}%"))
    if minPrice is not None:
        query = query.filter(models.Product.price >= float(minPrice))
    if maxPrice is not None:
        query = query.filter(models.Product.price <= float(maxPrice))
        
    return query.all()

