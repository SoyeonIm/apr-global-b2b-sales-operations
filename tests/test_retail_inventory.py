import unittest
from retail_inventory import build
class TestRetailInventory(unittest.TestCase):
    def setUp(self): self.rows=build()
    def test_no_sales_not_zero_cover(self):
        r=next(r for r in self.rows if r['sku']=='PAD-CLUB')
        self.assertIsNone(r['weeks_cover']);self.assertIn('무판매',r['risk'])
    def test_same_sku_imbalance(self):
        a,b=[r for r in self.rows if r['sku']=='PAD-STD']
        self.assertIn('반복 품절',a['risk']);self.assertGreater(b['excess_units'],0)
    def test_shelf_life(self):
        r=next(r for r in self.rows if r['remaining_shelf_days']==95)
        self.assertTrue(r['shelf_risk']);self.assertTrue(r['receipt_shelf_risk'])
    def test_device_no_expiry(self):
        r=next(r for r in self.rows if r['sku']=='BOOSTER')
        self.assertFalse(r['shelf_risk']);self.assertFalse(r['receipt_shelf_risk'])
