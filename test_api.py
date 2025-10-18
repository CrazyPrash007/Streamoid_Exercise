#!/usr/bin/env python3
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_get_products():
    print("🧪 Testing /products endpoint...")
    
    try:
        response = requests.get(f"{BASE_URL}/products")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            products = response.json()
            print(f"Total products returned: {len(products)}")
            
            if products:
                print("Sample product:")
                print(json.dumps(products[0], indent=2))
                
                # Check data types
                sample = products[0]
                print(f"\nData types in response:")
                print(f"price type: {type(sample.get('price'))}")
                print(f"mrp type: {type(sample.get('mrp'))}")
                print(f"quantity type: {type(sample.get('quantity'))}")
            else:
                print("❌ No products found in database")
        else:
            print(f"❌ Error: {response.text}")
    except Exception as e:
        print(f"❌ Request failed: {e}")

def test_search_products():
    print("\n🔍 Testing /products/search endpoint...")
    
    
    test_cases = [
        {"params": {}, "description": "No filters"},
        {"params": {"brand": "Nike"}, "description": "Filter by brand"},
        {"params": {"minPrice": 100, "maxPrice": 1000}, "description": "Price range"},
        {"params": {"brand": "Nike", "minPrice": 500}, "description": "Brand + min price"},
    ]
    
    for case in test_cases:
        print(f"\n📝 Test: {case['description']}")
        print(f"Params: {case['params']}")
        
        try:
            response = requests.get(f"{BASE_URL}/products/search", params=case['params'])
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                products = response.json()
                print(f"Products returned: {len(products)}")
                
                if products and case['params'].get('minPrice'):
                    minPrice = case['params']['minPrice']
                    prices = [p['price'] for p in products]
                    valid_prices = all(p >= minPrice for p in prices)
                    print(f"Price filter working: {'✅' if valid_prices else '❌'}")
                    if not valid_prices:
                        print(f"Found prices: {prices[:5]}...")
            else:
                print(f"❌ Error: {response.text}")
        except Exception as e:
            print(f"❌ Request failed: {e}")

def test_database_direct():
    print("\n🗄️ Testing database directly...")
    
    try:
        from sqlalchemy.orm import Session
        from database import SessionLocal
        import models
        
        db = SessionLocal()
        try:
            total = db.query(models.Product).count()
            print(f"Total products in database: {total}")
            
            if total > 0:
                sample = db.query(models.Product).first()
                print(f"\nSample product from DB:")
                print(f"SKU: {sample.sku}")
                print(f"Name: {sample.name}")
                print(f"Brand: {sample.brand}")
                print(f"Price: {sample.price} (type: {type(sample.price)})")
                print(f"MRP: {sample.mrp} (type: {type(sample.mrp)})")
                
                filtered = db.query(models.Product).filter(models.Product.price <= 1000).count()
                print(f"Products with price <= 1000: {filtered}")
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"❌ Database test failed: {e}")

if __name__ == "__main__":
    print("🚀 Starting API Debug Tests\n")
    print("="*50)
    
    test_get_products()
    test_search_products() 
    test_database_direct()
    
    print("\n" + "="*50)
    print("✅ Tests completed!")