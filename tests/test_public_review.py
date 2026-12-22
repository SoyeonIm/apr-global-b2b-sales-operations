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

class TestProductMaster(unittest.TestCase):
    def test_identifier_check_digit(self):
        from analytics import gtin_valid
        self.assertTrue(gtin_valid('8800256114665'))
        self.assertFalse(gtin_valid('8800256114666'))
        self.assertFalse(gtin_valid(''))
    def test_sql_join(self):
        from analytics import reconcile
        master,pairs=reconcile()
        self.assertEqual(len(master),6)
        self.assertEqual(len(pairs),3)
        self.assertEqual(pairs.gtin.nunique(),3)
        self.assertEqual((pairs.match_type=='UPC 일치').sum(),2)
    def test_marketplace_origin(self):
        from analytics import reconcile
        _,pairs=reconcile()
        pad=pairs.loc[pairs.gtin=='8800256114665'].iloc[0]
        self.assertEqual(pad.nz_availability,'Located outside New Zealand')
        self.assertEqual(pad.match_type,'상품 식별번호 일치')
    def test_page_integrated(self):
        from pathlib import Path
        page=(Path(__file__).resolve().parents[1]/'index.html').read_text()
        self.assertIn('Soyeon Im',page)
        self.assertNotIn('Soyeon Joy Im',page)
        self.assertNotIn('href="output/',page)
        self.assertIn('8800256114665',page)
        self.assertEqual(page.count('<section>'),5)
