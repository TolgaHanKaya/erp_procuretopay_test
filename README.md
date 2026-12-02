# ERP Procure-to-Pay (P2P) Logic Test

A lightweight, headless **Python & SQLite** test prototype validating core ERP procurement rules, relational data integrity, and **Moving Average Price (MAP)** valuation.

## Data Model & Process Flow

```mermaid
erDiagram
    MATERIALS ||--o{ PURCHASE_ORDERS : "1:N"
    PURCHASE_ORDERS ||--o{ STOCK_MOVEMENTS : "1:N"

    MATERIALS {
        string material_id PK
        string name
        int stock_qty
        float moving_avg_price
    }
    PURCHASE_ORDERS {
        int po_id PK
        string material_id FK
        int ordered_qty
        int received_qty
        float unit_price
        string status
    }
    STOCK_MOVEMENTS {
        int movement_id PK
        int po_id FK
        string material_id
        string movement_type
        int qty
    }
```

```mermaid
flowchart LR
    Start([Start]) --> A[Create Material]
    A --> B[Create Purchase Order]
    B --> C[Post Goods Receipt]
    C --> D{Qty <= Remaining?}
    D -- No --> E([Block Overdelivery])
    D -- Yes --> F[Recalculate MAP & Stock]
    F --> G[Update PO Status & Log]
    G --> End([End])
```

## Validated Business Rules
* **Master Data Gate:** Purchase orders require an existing material record.
* **Overdelivery Block:** Incoming quantity cannot exceed remaining open PO balance (`ordered_qty - received_qty`).
* **Moving Average Price (MAP):** Dynamically recalculated on every receipt:
  $$\text{New MAP} = \frac{(\text{Current Stock} \times \text{Current MAP}) + (\text{Incoming Qty} \times \text{PO Unit Price})}{\text{Current Stock} + \text{Incoming Qty}}$$
* **ERP Reference:** Maps to standard P2P flows (e.g., SAP MM: `MM01` $\rightarrow$ `ME21N` $\rightarrow$ `MIGO 101`).

## Files & Usage
* `database.py` — Creates the SQLite tables.
* `erp_logic.py` — Core business validations and MAP logic.
* `main.py` — Runs a single-item test scenario (full delivery, partial delivery with price variance, overdelivery block, and PO completion).

```bash
python main.py
```

```text
--- STARTING ERP PROCURE-TO-PAY SIMULATION ---

[MASTER DATA] Material created: MAT-1001 - Raw Cotton Yarn
[PROCUREMENT] Purchase Order created. PO No: 1 | Qty: 100 | Price: $10.0
[GOODS RECEIPT] Posted 100 units. New Stock: 100 | New MAP: $10.0
--------------------------------------------------
[PROCUREMENT] Purchase Order created. PO No: 2 | Qty: 100 | Price: $16.0
[GOODS RECEIPT] Posted 60 units. New Stock: 160 | New MAP: $12.25
[RECEIPT ERROR] Overdelivery blocked! Remaining open PO quantity: 40
[GOODS RECEIPT] Posted 40 units. New Stock: 200 | New MAP: $13.0
```