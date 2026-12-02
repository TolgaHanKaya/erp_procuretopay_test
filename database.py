import sqlite3

def init_db():
    # Connect to SQLite database (creates file if not exists)
    conn = sqlite3.connect("erp_data.db")
    cursor = conn.cursor()

    # Material Master Table (SAP Equivalent: MARA / MBEW)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS materials (
        material_id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        stock_qty REAL DEFAULT 0,
        moving_avg_price REAL DEFAULT 0
    )
    """)

    # Purchase Orders Table (SAP Equivalent: EKKO / EKPO)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS purchase_orders (
        po_id INTEGER PRIMARY KEY AUTOINCREMENT,
        material_id TEXT NOT NULL,
        ordered_qty REAL NOT NULL,
        received_qty REAL DEFAULT 0,
        unit_price REAL NOT NULL,
        status TEXT DEFAULT 'OPEN',
        FOREIGN KEY (material_id) REFERENCES materials(material_id)
    )
    """)

    # Material Documents / Stock Movements Table (SAP Equivalent: MATDOC / MIGO)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS stock_movements (
        movement_id INTEGER PRIMARY KEY AUTOINCREMENT,
        po_id INTEGER NOT NULL,
        material_id TEXT NOT NULL,
        movement_type TEXT DEFAULT '101',
        qty REAL NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (po_id) REFERENCES purchase_orders(po_id)
    )
    """)

    conn.commit()
    conn.close()
    print("[DB] SAP MM Database (erp_data.db) initialized successfully.")

if __name__ == "__main__":
    init_db()