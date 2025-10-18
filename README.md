# Product Catalog Backend Service

A high-performance backend service built with **FastAPI** to upload, validate, and query product catalog data from a CSV file.

---

## Features

-   **High-Speed CSV Upload**: Endpoint to upload a product catalog in CSV format.
-   **Robust Data Validation**: Each row from the CSV is validated against a set of rules (`price <= mrp`, `quantity >= 0`, etc.).
-   **Database Storage**: Valid products are stored in a persistent SQLite database.
-   **Paginated Listing**: API to retrieve a paginated list of all products.
-   **Advanced Search**: API to search for products by brand, color, and price range.
-   **Dockerized**: Comes with a `Dockerfile` for easy setup and deployment in any environment.

---

## Tech Stack

-   **Backend**: Python 3.10+
-   **Framework**: `FastAPI`
-   **Server**: `Uvicorn`
-   **Database ORM**: `SQLAlchemy`
-   **Data Validation**: `Pydantic`
-   **Database**: `SQLite`

---

## Setup and Running the Application

### Prerequisites

-   Python 3.8+
-   Docker (optional, for containerized setup)

### Option 1: Local Setup (Without Docker)

1.  **Prepare Files:** Create a project directory and save all the provided files (`main.py`, `database.py`, `models.py`, `schemas.py`, `crud.py`, `requirements.txt`, and `Dockerfile`) inside it.

2.  **Create & Activate Virtual Environment:**
    ```powershell
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the Application:**
    ```powershell
    python -m uvicorn main:app --reload
    ```
    The application will be running at: http://127.0.0.1:8000

### Option 2: Docker Setup

1.  **Build the Docker Image:**
    ```bash
    docker build -t product-catalog-service .
    ```

2.  **Run the Docker Container:**
    ```bash
    docker run -d -p 8000:8000 --name product-service-container product-catalog-service
    ```
    > The application will be accessible at `http://localhost:8000`.

---

## API Documentation

The service provides interactive API documentation (via Swagger UI) which is available at `http://localhost:8000/docs`.

### 1) Upload Products CSV

Method: POST

Path: `/upload`

Description: Upload a CSV file of products. The file is parsed, validated, and valid rows are stored in the database. The request body must be `multipart/form-data`.

**Example `curl` Command:**

```bash
curl -X POST \
    -F "file=@products.csv" \
    http://localhost:8000/upload
```

Required CSV columns:
- sku (string, required)
- name (string, required)
- brand (string, required)
- mrp (float, required, > 0)
- price (float, required, > 0, <= mrp)
- quantity (integer, required, >= 0)
- color (string, optional)
- size (string, optional)

Sample success response:
```json
{
    "stored": 10,
    "failed": []
}
```

Sample partial-failure response:
```json
{
    "stored": 7,
    "failed": [
        {
            "row": 5,
            "data": {
                "sku": "SKU005",
                "name": "Invalid Product",
                "brand": "TestBrand",
                "mrp": "1000",
                "price": "1500",
                "quantity": "10"
            },
            "error": "Price cannot be greater than MRP"
        }
    ]
}
```

Common errors:
- 400 Invalid file type (must be text/csv)
- 400 Missing required CSV columns

---

### 2) List Products (Pagination)

Method: GET

Path: `/products`

Query params:
- `page` (int, default 1, min 1)
- `limit` (int, default 10, min 1, max 100)

Example:
```bash
curl "http://localhost:8000/products?page=1&limit=10"
```

Sample response:
```json
[
    {
        "sku": "TSHIRT-RED-001",
        "name": "Classic Cotton T-Shirt",
        "brand": "StreamThreads",
        "color": "Red",
        "size": "M",
        "mrp": 799.0,
        "price": 499.0,
        "quantity": 20
    }
]
```

---

### 3) Search Products

Method: GET

Path: `/products/search`

Query params (all optional):
- `brand` (string) – case-insensitive partial match
- `color` (string) – case-insensitive partial match
- `minPrice` (float) – minimum price (inclusive)
- `maxPrice` (float) – maximum price (inclusive)

Examples:
```bash
curl "http://localhost:8000/products/search?brand=Nike"
curl "http://localhost:8000/products/search?minPrice=500&maxPrice=1500"
curl "http://localhost:8000/products/search?brand=Adidas&color=White&minPrice=800"
```

Sample response:
```json
[
    {
        "sku": "TSHIRT-GRY-S",
        "name": "Graphic Tee",
        "brand": "UrbanEdge",
        "color": "Grey",
        "size": "S",
        "mrp": 899.0,
        "price": 699.0,
        "quantity": 30
    }
]
```

---

### 4) Clear All Products

Method: DELETE

Path: `/products/clear`

Description: Clears all products from the database. Use this before uploading a new CSV if you want a clean replace.

Example:
```bash
curl -X DELETE http://localhost:8000/products/clear
```

Sample response:
```json
{ "message": "Cleared 20 products from database" }
```

---

## Testing Instructions

### Test with Postman
1. Start server: http://127.0.0.1:8000
2. Use POST /upload with Body type = form-data, key = `file`, value = choose a CSV file (e.g., `products.csv`).
3. Use GET /products to verify pagination works.
4. Use GET /products/search with different parameter combinations to verify filters.
5. Use DELETE /products/clear to wipe the table before a fresh upload.

### Test with curl
```bash
# Clear table
curl -X DELETE http://127.0.0.1:8000/products/clear

# Upload
curl -X POST -F "file=@products.csv" http://127.0.0.1:8000/upload

# List
curl "http://127.0.0.1:8000/products?page=1&limit=10"

# Search
curl "http://127.0.0.1:8000/products/search?brand=UrbanEdge&minPrice=600&maxPrice=3000"
```

### Sample CSV
Create `products.csv` in the project root. Example:
```csv
sku,name,brand,color,size,mrp,price,quantity
TSHIRT-RED-001,Classic Cotton T-Shirt,StreamThreads,Red,M,799,499,20
JEANS-BLU-032,Slim Fit Jeans,DenimWorks,Blue,32,1999,1599,15
```

### Validation failure examples
- Missing required columns → 400 with message of missing columns
- price > mrp → row appears in `failed` with: `Price cannot be greater than MRP`
- quantity < 0 → row appears in `failed` with: `Quantity must be greater than or equal to 0`