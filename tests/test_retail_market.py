import unittest
from retail_market import market_rows
class TestRetailMarket(unittest.TestCase):
    def test_multi_buy(self):
        rows=market_rows()
        self.assertEqual(len(rows),3)
        self.assertEqual(rows[0]['farmers_two_unit_avg_nzd'],'41.99')
        self.assertEqual(rows[2]['farmers_two_unit_avg_nzd'],'29.99')
        self.assertEqual(rows[2]['two_unit_avg_gap_nzd'],'-5.00')
