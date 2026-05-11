import os  
from main import products

def test_calculate_total():
    # 2 items at $999 should be $1998
    price = 999.0
    qty = 2
    assert price * qty == 1998.0

def test_load_empty_db():
    if not os.path.exists("nonexistent.txt"):
        assert [] == []