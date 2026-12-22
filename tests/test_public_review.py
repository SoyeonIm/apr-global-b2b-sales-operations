import unittest
from report import build
class TestPublicReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.target,cls.expiry,cls.nz=build()
    def test_target_floor_sorted(self):
        self.assertEqual(len(self.target),10)
        self.assertEqual(self.target[0]['monthly_purchase_floor'],189000)
    def test_shelf_date(self):
        r=next(x for x in self.expiry if x['product']=='Retinol Boosting Serum')
        self.assertEqual(r['remaining_days'],150)
        self.assertEqual(float(r['discount_pct']),30)
    def test_missing_shelf_not_estimated(self):
        r=next(x for x in self.expiry if x['retailer']=='HIKOCO')
        self.assertEqual(r['remaining_days'],'')
        self.assertEqual(r['display_status'],'Unconfirmed')
    def test_promo(self):
        r=next(x for x in self.nz if x['product']=='PDRN Pink Collagen Gel Mask')
        self.assertEqual(r['farmers_pair_avg_nzd'],'29.99')
        self.assertEqual(r['price_gap_nzd'],'-5.00')
