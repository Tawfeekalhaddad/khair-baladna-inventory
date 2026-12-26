import tempfile
import unittest
from pathlib import Path
from inventory_db import InventoryRepository


class TestInventory(unittest.TestCase):
    def test_movement_triggers_critical_shortage(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = str(Path(tmp) / "test.db")
            repo = InventoryRepository(db)
            repo.upsert_item("SKU-1", "Relief Pack", 20, min_threshold=10)
            new_qty = repo.record_movement("SKU-1", -12, "Cairo Outreach")
            self.assertEqual(new_qty, 8)
            shortages = repo.critical_shortages()
            self.assertEqual(len(shortages), 1)
            self.assertEqual(shortages[0]["sku"], "SKU-1")


if __name__ == "__main__":
    unittest.main()
