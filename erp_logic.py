import sqlite3

def get_connection():
    return sqlite3.connect("erp_data.db")

# 1. Create Material Master Data
def create_material(material_id, name):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO materials (material_id, name) VALUES (?, ?)",
            (material_id, name)
        )
        conn.commit()
        print(f"[MASTER DATA] Material created: {material_id} - {name}")
    except sqlite3.IntegrityError:
        print(f"[ERROR] Material {material_id} already exists!")
    finally:
        conn.close()

# 2. Create Purchase Order
def create_po(material_id, ordered_qty, unit_price):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT material_id FROM materials WHERE material_id = ?", (material_id,))
    if not cursor.fetchone():
        print(f"[ERROR] Material {material_id} not found. Register material master data first.")
        conn.close()
        return None

    cursor.execute(
        "INSERT INTO purchase_orders (material_id, ordered_qty, unit_price) VALUES (?, ?, ?)",
        (material_id, ordered_qty, unit_price)
    )
    po_id = cursor.lastrowid
    conn.commit()
    conn.close()
    print(f"[PROCUREMENT] Purchase Order created. PO No: {po_id} | Qty: {ordered_qty} | Price: ${unit_price}")
    return po_id

# 3. Goods Receipt & Moving Average Price (MAP) Calculation
def receive_goods(po_id, incoming_qty):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT material_id, ordered_qty, received_qty, unit_price, status FROM purchase_orders WHERE po_id = ?", (po_id,))
    po = cursor.fetchone()

    if not po:
        print(f"[ERROR] Purchase Order {po_id} not found.")
        conn.close()
        return

    material_id, ordered_qty, received_qty, po_price, status = po

    # BUSINESS RULE 1: Prevent Overdelivery
    remaining_qty = ordered_qty - received_qty
    if status == 'COMPLETED' or incoming_qty > remaining_qty:
        print(f"[RECEIPT ERROR] Overdelivery blocked! Remaining open PO quantity: {remaining_qty}")
        conn.close()
        return

    cursor.execute("SELECT stock_qty, moving_avg_price FROM materials WHERE material_id = ?", (material_id,))
    current_stock, current_price = cursor.fetchone()

    # BUSINESS RULE 2: Calculate Moving Average Price (MAP)
    total_current_value = current_stock * current_price
    incoming_value = incoming_qty * po_price
    new_stock = current_stock + incoming_qty
    new_avg_price = (total_current_value + incoming_value) / new_stock

    # Update Material Master stock & MAP
    cursor.execute(
        "UPDATE materials SET stock_qty = ?, moving_avg_price = ? WHERE material_id = ?",
        (new_stock, round(new_avg_price, 2), material_id)
    )

    # Update PO received quantity & status
    new_received = received_qty + incoming_qty
    new_status = 'COMPLETED' if new_received == ordered_qty else 'OPEN'
    cursor.execute(
        "UPDATE purchase_orders SET received_qty = ?, status = ? WHERE po_id = ?",
        (new_received, new_status, po_id)
    )

    # Log Inventory Movement (Goods Receipt - GR)
    cursor.execute(
        "INSERT INTO stock_movements (po_id, material_id, movement_type, qty) VALUES (?, ?, 'GR', ?)",
        (po_id, material_id, incoming_qty)
    )

    conn.commit()
    conn.close()
    print(f"[GOODS RECEIPT] Posted {incoming_qty} units. New Stock: {new_stock} | New MAP: ${round(new_avg_price, 2)}")