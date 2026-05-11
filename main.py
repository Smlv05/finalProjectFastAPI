from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel
from typing import List, Optional
import json
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

API_TOKEN = os.getenv("MY_API_TOKEN", "default-fallback-if-missing")

# ------- Data Models -------
class Product(BaseModel):
    id: int
    name: str
    price: float

class Order(BaseModel):
    order_id: int
    product_id: int
    quantity: int

# ------- Database and Layered Architecture -------
# This separates the business logic from the controller
DB_FILE = "database.txt"

def load_orders() -> List[dict]:
    if not os.path.exists(DB_FILE) or os.stat(DB_FILE).st_size == 0:
        return []
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_orders(orders: List[dict]):
    with open(DB_FILE, "w") as f:
        json.dump(orders, f)

# ------- Basic Auth -------
# Min. 1 endpoint protected from anonymous access
def verify_token(x_token: str = Header(...)):
    if x_token != API_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid token")
    return x_token

# ------- Initial Data -------
products = [
    Product(id=1, name="Laptop", price=999.0),
    Product(id=2, name="Mouse", price=25.0)
]

# ------- Endpoints (Controller) -------

@app.get("/products")
def get_products():
    return {"products": products}

@app.post("/ordering", status_code=201)
def create_order(order: Order):
    product = next((p for p in products if p.id == order.product_id), None)
    if not product:
        raise HTTPException(status_code=404, detail="Product ID not found")
    
    if order.quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be greater than 0")

    total_price = product.price * order.quantity
    
    all_orders = load_orders()
    all_orders.append(order.dict())
    save_orders(all_orders)
    
    return {"message": "Order created", "total": round(total_price, 2)}

@app.get("/orders")
def get_all_orders(token: str = Depends(verify_token)):
    return {"orders_from_file": load_orders()}

@app.put("/orders/{order_id}")
def update_order(order_id: int, updated_qty: int):
    orders = load_orders()
    for o in orders:
        if o['order_id'] == order_id:
            o['quantity'] = updated_qty
            save_orders(orders)
            return {"message": f"Order {order_id} updated"}
    
    raise HTTPException(status_code=404, detail="Order not found")

@app.delete("/orders/{order_id}")
def delete_order(order_id: int):
    orders = load_orders()
    new_orders = [o for o in orders if o['order_id'] != order_id]
    
    if len(new_orders) == len(orders):
        raise HTTPException(status_code=404, detail="Order not found")
        
    save_orders(new_orders)
    return {"message": f"Order {order_id} deleted"}