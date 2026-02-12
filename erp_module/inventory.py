from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass
class TileStock:
    sku: str
    name: str
    unit: str = "box"
    quantity_on_hand: int = 0
    reserved_quantity: int = 0

    @property
    def available_quantity(self) -> int:
        return self.quantity_on_hand - self.reserved_quantity


class InventoryManager:
    """Inventory manager for ceramic tiles that tracks only quantities."""

    def __init__(self) -> None:
        self._tiles: Dict[str, TileStock] = {}

    def create_tile(self, sku: str, name: str, unit: str = "box") -> TileStock:
        if sku in self._tiles:
            raise ValueError(f"Tile with SKU '{sku}' already exists")

        tile = TileStock(sku=sku, name=name, unit=unit)
        self._tiles[sku] = tile
        return tile

    def get_tile(self, sku: str) -> TileStock:
        if sku not in self._tiles:
            raise KeyError(f"Tile with SKU '{sku}' not found")
        return self._tiles[sku]

    def add_stock(self, sku: str, quantity: int) -> int:
        if quantity <= 0:
            raise ValueError("Quantity to add must be positive")

        tile = self.get_tile(sku)
        tile.quantity_on_hand += quantity
        return tile.quantity_on_hand

    def remove_stock(self, sku: str, quantity: int) -> int:
        if quantity <= 0:
            raise ValueError("Quantity to remove must be positive")

        tile = self.get_tile(sku)
        if quantity > tile.available_quantity:
            raise ValueError(
                f"Not enough available stock for SKU '{sku}'. "
                f"Available: {tile.available_quantity}, requested: {quantity}"
            )

        tile.quantity_on_hand -= quantity
        return tile.quantity_on_hand

    def reserve_stock(self, sku: str, quantity: int) -> int:
        if quantity <= 0:
            raise ValueError("Quantity to reserve must be positive")

        tile = self.get_tile(sku)
        if quantity > tile.available_quantity:
            raise ValueError(
                f"Cannot reserve requested quantity for SKU '{sku}'. "
                f"Available: {tile.available_quantity}, requested: {quantity}"
            )

        tile.reserved_quantity += quantity
        return tile.reserved_quantity

    def release_reservation(self, sku: str, quantity: int) -> int:
        if quantity <= 0:
            raise ValueError("Quantity to release must be positive")

        tile = self.get_tile(sku)
        if quantity > tile.reserved_quantity:
            raise ValueError(
                f"Cannot release more than reserved quantity for SKU '{sku}'. "
                f"Reserved: {tile.reserved_quantity}, requested: {quantity}"
            )

        tile.reserved_quantity -= quantity
        return tile.reserved_quantity

    def consume_reserved_stock(self, sku: str, quantity: int) -> int:
        """Finalize reserved stock when shipment is completed."""
        if quantity <= 0:
            raise ValueError("Quantity to consume must be positive")

        tile = self.get_tile(sku)
        if quantity > tile.reserved_quantity:
            raise ValueError(
                f"Cannot consume more than reserved quantity for SKU '{sku}'. "
                f"Reserved: {tile.reserved_quantity}, requested: {quantity}"
            )

        tile.reserved_quantity -= quantity
        tile.quantity_on_hand -= quantity
        return tile.quantity_on_hand

    def stock_snapshot(self) -> dict[str, dict[str, int | str]]:
        return {
            sku: {
                "sku": tile.sku,
                "name": tile.name,
                "unit": tile.unit,
                "quantity_on_hand": tile.quantity_on_hand,
                "reserved_quantity": tile.reserved_quantity,
                "available_quantity": tile.available_quantity,
            }
            for sku, tile in self._tiles.items()
        }
