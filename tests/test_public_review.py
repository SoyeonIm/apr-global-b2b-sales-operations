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
    def test_confirmed_shelf_rows(self):
        self.assertEqual(len(self.expiry),5)
        self.assertTrue(all(r['expiry'] and r['display_status'] in ('Add to cart','Sold out') for r in self.expiry))
    def test_promo(self):
        r=next(x for x in self.nz if x['product']=='PDRN Pink Collagen Gel Mask')
        self.assertEqual(r['farmers_pair_avg_nzd'],'29.99')
        self.assertEqual(r['price_gap_nzd'],'-5.00')
        self.assertEqual(r['farmers_pair_total_nzd'],'59.99')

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
        self.assertEqual((pairs.pack_match=='규격 일치').sum(),2)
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
        self.assertEqual(page.count('<section>'),6)
        self.assertNotIn('HIKOCO',page)
        self.assertNotIn('미확인',page)
        self.assertNotIn('매니저 미팅',page)
        self.assertNotIn('경험을 바탕',page)
        self.assertIn('분석 과정',page)
    def test_bundle_components(self):
        from decimal import Decimal
        from analytics import bundle_review,target_item_master
        rows,total,bundle,saving=bundle_review()
        self.assertEqual(len(target_item_master()),10)
        self.assertEqual(len(rows),4)
        self.assertEqual((total,bundle,saving),(Decimal('81.96'),Decimal('77.86'),Decimal('4.10')))
    def test_asset_integrity(self):
        import csv
        from pathlib import Path
        base=Path(__file__).resolve().parents[1]
        with (base/'data/product_images.csv').open() as f:
            assets=list(csv.DictReader(f))
        self.assertEqual(len(assets),18)
        for row in assets:
            asset=base/'assets/products'/row['asset']
            self.assertTrue(asset.is_file())
            self.assertIn('assets/products/'+row['asset'],(base/'index.html').read_text())


    def test_normalize_pack(self):
        from analytics import normalize_pack
        self.assertEqual(normalize_pack('30ml'),'30 ml')
        self.assertEqual(normalize_pack('70 pads'),'70 ct')
        self.assertEqual(normalize_pack(''),'')
    def test_bundle_expansion_and_capacity(self):
        from analytics import bundle_demand,complete_bundle_capacity
        # Unit tests exercise calculations, not real inventory.
        self.assertEqual(bundle_demand(2,{'95087440':3})['95087440'],5)
        self.assertEqual(bundle_demand(1),{k:1 for k in ['95087439','95087440','95087436','95087438']})
        self.assertEqual(complete_bundle_capacity({'95087439':4,'95087440':2,'95087436':5,'95087438':3}),2)
        self.assertEqual(complete_bundle_capacity({'95087439':0,'95087440':2,'95087436':5,'95087438':3}),0)
        with self.assertRaises(ValueError):
            complete_bundle_capacity({'95087439':4})
