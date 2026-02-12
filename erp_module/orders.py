from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List

from .inventory import InventoryManager


class OrderStatus(str, Enum):
    DRAFT = "draft"
    CONFIRMED = "confirmed"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"


@dataclass
class OrderLine:
    sku: str
    quantity: int


@dataclass
class TileOrder:
    order_id: str
    customer_name: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    status: OrderStatus = OrderStatus.DRAFT
    lines: List[OrderLine] = field(default_factory=list)

    @property
    def total_quantity(self) -> int:
        return sum(line.quantity for line in self.lines)


class OrderManager:
    """Order manager for ceramic tile quantities without pricing."""

    def __init__(self, inventory: InventoryManager) -> None:
        self.inventory = inventory
        self._orders: Dict[str, TileOrder] = {}

    def create_order(self, order_id: str, customer_name: str) -> TileOrder:
        if order_id in self._orders:
            raise ValueError(f"Order '{order_id}' already exists")

        order = TileOrder(order_id=order_id, customer_name=customer_name)
        self._orders[order_id] = order
        return order

    def get_order(self, order_id: str) -> TileOrder:
        if order_id not in self._orders:
            raise KeyError(f"Order '{order_id}' not found")
        return self._orders[order_id]

    def add_line(self, order_id: str, sku: str, quantity: int) -> TileOrder:
        if quantity <= 0:
            raise ValueError("Order line quantity must be positive")

        order = self.get_order(order_id)
        if order.status != OrderStatus.DRAFT:
            raise ValueError("Can only add lines while order is in draft status")

        self.inventory.get_tile(sku)
        order.lines.append(OrderLine(sku=sku, quantity=quantity))
        return order

    def confirm_order(self, order_id: str) -> TileOrder:
        order = self.get_order(order_id)
        if order.status != OrderStatus.DRAFT:
            raise ValueError("Only draft orders can be confirmed")
        if not order.lines:
            raise ValueError("Cannot confirm an order with no lines")

        for line in order.lines:
            self.inventory.reserve_stock(line.sku, line.quantity)

        order.status = OrderStatus.CONFIRMED
        return order

    def fulfill_order(self, order_id: str) -> TileOrder:
        order = self.get_order(order_id)
        if order.status != OrderStatus.CONFIRMED:
            raise ValueError("Only confirmed orders can be fulfilled")

        for line in order.lines:
            self.inventory.consume_reserved_stock(line.sku, line.quantity)

        order.status = OrderStatus.FULFILLED
        return order

    def cancel_order(self, order_id: str) -> TileOrder:
        order = self.get_order(order_id)
        if order.status == OrderStatus.FULFILLED:
            raise ValueError("Fulfilled orders cannot be cancelled")

        if order.status == OrderStatus.CONFIRMED:
            for line in order.lines:
                self.inventory.release_reservation(line.sku, line.quantity)

        order.status = OrderStatus.CANCELLED
        return order

    def order_snapshot(self) -> dict[str, dict[str, object]]:
        return {
            order_id: {
                "order_id": order.order_id,
                "customer_name": order.customer_name,
                "status": order.status.value,
                "total_quantity": order.total_quantity,
                "lines": [
                    {
                        "sku": line.sku,
                        "quantity": line.quantity,
                    }
                    for line in order.lines
                ],
            }
            for order_id, order in self._orders.items()
        }
