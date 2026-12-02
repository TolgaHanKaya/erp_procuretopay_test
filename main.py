from database import init_db
from erp_logic import create_material, create_po, receive_goods

def run_simulation():
    print("--- STARTING ERP PROCURE-TO-PAY SIMULATION ---\n")
    
    # Step 1: Initialize Database
    init_db()
    
    # Step 2: Create Material Master Data
    create_material("MAT-1001", "Raw Cotton Yarn")
    
    # Step 3: First Purchase Order & Full Delivery
    po1 = create_po("MAT-1001", ordered_qty=100, unit_price=10.0)
    receive_goods(po1, incoming_qty=100)  # Expected MAP: $10.00
    
    print("-" * 50)
    
    # Step 4: Second Purchase Order at Higher Price (Tests MAP & Partial Delivery)
    po2 = create_po("MAT-1001", ordered_qty=100, unit_price=16.0)
    receive_goods(po2, incoming_qty=60)   # Expected MAP: (100*10 + 60*16) / 160 = $12.25
    
    # Step 5: Test Business Rule (Overdelivery Block)
    receive_goods(po2, incoming_qty=50)   # Should fail! Only 40 units remaining
    
    # Step 6: Complete Remaining Delivery
    receive_goods(po2, incoming_qty=40)   # Expected MAP: (160*12.25 + 40*16) / 200 = $13.00

if __name__ == "__main__":
    run_simulation()