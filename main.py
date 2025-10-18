import csv
import io
from typing import List, Optional

from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

import crud
import models
import schemas
from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Streamoid Product Catalog Service",
    description="An API service to upload, validate, and query product catalog data from a CSV file.",
    version="1.0.0",
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/upload", response_model=schemas.UploadResponse)
def upload_product_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
  
    if file.content_type != 'text/csv':
        raise HTTPException(400, detail="Invalid file type. Please upload a CSV file.")

    contents = file.file.read()
    buffer = io.StringIO(contents.decode('utf-8'))
    csv_reader = csv.DictReader(buffer)

    stored_count = 0
    failed_entries = []
    
    required_headers = {'sku', 'name', 'brand', 'mrp', 'price', 'quantity'}
    if not required_headers.issubset(set(csv_reader.fieldnames or [])):
        missing_headers = required_headers - set(csv_reader.fieldnames or [])
        raise HTTPException(
            status_code=400, 
            detail=f"Missing required columns in CSV: {', '.join(missing_headers)}"
        )

    for row_num, row in enumerate(csv_reader, start=2):
        try:
            validation_errors = []
            
            required_fields = {'sku', 'name', 'brand', 'mrp', 'price'}
            
            
            for field in required_fields:
                value = row.get(field)
                if value is None or str(value).strip() == '' or str(value).lower() == 'none':
                    validation_errors.append(f"'{field}' is required and cannot be empty")
            
            quantity_value = row.get('quantity')
            if quantity_value is None or str(quantity_value).strip() == '':
                validation_errors.append("'quantity' is required and cannot be empty")
            
            
            if validation_errors:
                failed_entries.append({
                    "row": row_num, 
                    "data": row, 
                    "error": "; ".join(validation_errors)
                })
                continue
            
            try:
                mrp = float(row['mrp'])
                price = float(row['price'])
                quantity = int(row['quantity'])
                
                
                if price > mrp:
                    validation_errors.append("Price cannot be greater than MRP")
                
                if quantity < 0:
                    validation_errors.append("Quantity must be greater than or equal to 0")
                
                if mrp <= 0:
                    validation_errors.append("MRP must be greater than 0")
                
                if price <= 0:
                    validation_errors.append("Price must be greater than 0")
                
                if validation_errors:
                    failed_entries.append({
                        "row": row_num, 
                        "data": row, 
                        "error": "; ".join(validation_errors)
                    })
                    continue
                    
            except ValueError as ve:
                failed_entries.append({
                    "row": row_num, 
                    "data": row, 
                    "error": f"Invalid numeric values: {str(ve)}"
                })
                continue
            
            product_data = schemas.ProductCreate(**row)
            crud.create_product(db=db, product=product_data)
            stored_count += 1
            
        except Exception as e:
            failed_entries.append({"row": row_num, "data": row, "error": str(e)})
            
    buffer.close()
    file.file.close()

    return {"stored": stored_count, "failed": failed_entries}


@app.get("/products", response_model=List[schemas.Product])
def read_products(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Number of items per page"),
    db: Session = Depends(get_db)
):

    skip = (page - 1) * limit
    products = crud.get_products(db, skip=skip, limit=limit)
    return products


@app.get("/products/search", response_model=List[schemas.Product])
def search_products(
    brand: Optional[str] = Query(None, description="Filter by brand name"),
    color: Optional[str] = Query(None, description="Filter by color"),
    minPrice: Optional[float] = Query(None, ge=0, description="Minimum price"),
    maxPrice: Optional[float] = Query(None, ge=0, description="Maximum price"),
    db: Session = Depends(get_db)
):
    products = crud.search_products(
        db=db,
        brand=brand,
        color=color,
        minPrice=minPrice,
        maxPrice=maxPrice
    )
    return products


@app.delete("/products/clear")
def clear_all_products(db: Session = Depends(get_db)):
    
    deleted_count = db.query(models.Product).delete()
    db.commit()
    return {"message": f"Cleared {deleted_count} products from database"}

