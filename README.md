# Ceramic Tiles ERP Module (Quantity-Only)

This repository now contains a **ceramic tiles order management and inventory management module** for ERP workflows.

## Scope
- Tracks tile inventory by **quantity only** (no pricing fields anywhere).
- Manages tile orders with lifecycle states:
  - `draft`
  - `confirmed` (stock reserved)
  - `fulfilled` (reserved stock consumed)
  - `cancelled` (reservation released if needed)

## Components
- `erp_module/inventory.py`
  - Tile registration (SKU, name, unit)
  - Stock in/out
  - Stock reservation and reservation release
  - Reserved stock consumption on fulfillment
- `erp_module/orders.py`
  - Order creation
  - Add order lines (SKU + quantity)
  - Confirm, fulfill, cancel
  - Order snapshots for integrations

## Quick usage
```python
from erp_module import InventoryManager, OrderManager

inventory = InventoryManager()
inventory.create_tile("TILE-600X600-WHITE", "White Vitrified 600x600", unit="box")
inventory.add_stock("TILE-600X600-WHITE", 200)

orders = OrderManager(inventory)
orders.create_order("ORD-001", "ABC Builders")
orders.add_line("ORD-001", "TILE-600X600-WHITE", 60)
orders.confirm_order("ORD-001")   # reserves 60
orders.fulfill_order("ORD-001")   # consumes 60

print(inventory.stock_snapshot())
print(orders.order_snapshot())
```

## Run tests
```bash
python -m unittest discover -s tests -p 'test_*.py'
```
