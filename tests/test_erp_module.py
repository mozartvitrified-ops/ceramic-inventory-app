import unittest

from erp_module import InventoryManager, OrderManager, OrderStatus


class TestInventoryManager(unittest.TestCase):
    def setUp(self):
        self.inventory = InventoryManager()
        self.inventory.create_tile("SKU-1", "Matte Beige Tile")

    def test_stock_add_and_remove(self):
        self.inventory.add_stock("SKU-1", 100)
        self.assertEqual(self.inventory.get_tile("SKU-1").quantity_on_hand, 100)

        self.inventory.remove_stock("SKU-1", 20)
        tile = self.inventory.get_tile("SKU-1")
        self.assertEqual(tile.quantity_on_hand, 80)
        self.assertEqual(tile.available_quantity, 80)

    def test_reservation_lifecycle(self):
        self.inventory.add_stock("SKU-1", 50)
        self.inventory.reserve_stock("SKU-1", 30)

        tile = self.inventory.get_tile("SKU-1")
        self.assertEqual(tile.reserved_quantity, 30)
        self.assertEqual(tile.available_quantity, 20)

        self.inventory.release_reservation("SKU-1", 10)
        self.assertEqual(self.inventory.get_tile("SKU-1").reserved_quantity, 20)


class TestOrderManager(unittest.TestCase):
    def setUp(self):
        self.inventory = InventoryManager()
        self.inventory.create_tile("SKU-1", "Gloss White Tile")
        self.inventory.add_stock("SKU-1", 120)
        self.orders = OrderManager(self.inventory)

    def test_confirm_and_fulfill_order(self):
        self.orders.create_order("ORD-1", "Project Alpha")
        self.orders.add_line("ORD-1", "SKU-1", 70)

        confirmed = self.orders.confirm_order("ORD-1")
        self.assertEqual(confirmed.status, OrderStatus.CONFIRMED)
        self.assertEqual(self.inventory.get_tile("SKU-1").reserved_quantity, 70)

        fulfilled = self.orders.fulfill_order("ORD-1")
        tile = self.inventory.get_tile("SKU-1")

        self.assertEqual(fulfilled.status, OrderStatus.FULFILLED)
        self.assertEqual(tile.quantity_on_hand, 50)
        self.assertEqual(tile.reserved_quantity, 0)
        self.assertEqual(tile.available_quantity, 50)

    def test_cancel_confirmed_order_releases_reservation(self):
        self.orders.create_order("ORD-2", "Project Beta")
        self.orders.add_line("ORD-2", "SKU-1", 40)
        self.orders.confirm_order("ORD-2")

        cancelled = self.orders.cancel_order("ORD-2")
        tile = self.inventory.get_tile("SKU-1")

        self.assertEqual(cancelled.status, OrderStatus.CANCELLED)
        self.assertEqual(tile.quantity_on_hand, 120)
        self.assertEqual(tile.reserved_quantity, 0)
        self.assertEqual(tile.available_quantity, 120)


if __name__ == "__main__":
    unittest.main()
