import unittest
from ops_control import build
class TestControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r=build()
    def test_guardrail(self):
        self.assertTrue(self.r['recommended']['guardrail_pass'])
        self.assertEqual(self.r['recommended']['option_id'],'101')
        self.assertEqual(self.r['recommended']['delta_units'],750)
        self.assertFalse(next(x for x in self.r['options'] if x['option_id']=='111')['guardrail_pass'])
    def test_eight_options(self):
        self.assertEqual(len(self.r['options']),8)
        self.assertEqual(len(set(x['option_id'] for x in self.r['options'])),8)
    def test_control_totals(self):
        rows=self.r['orders']
        self.assertEqual(sum(x['allocated'] for x in rows),self.r['recommended']['allocated'])
        self.assertEqual(sum(x['gap'] for x in rows),self.r['recommended']['unfilled'])
    def test_doc_hold(self):
        x=next(x for x in self.r['orders'] if x['po']=='PO-007')
        self.assertEqual(x['allocated'],0)
    def test_delivery_pending_not_success(self):
        k=self.r['delivery_kpi'];self.assertEqual(k['due_lines'],6)
        self.assertEqual(k['otif_pass'],3);self.assertEqual(k['pending_receipt'],1)
        self.assertIsNone(next(x for x in self.r['delivery'] if x['po']=='H-005')['otif'])
    def test_stock_difference_blocks_excess_value(self):
        r=next(r for r in self.r['retail'] if r['sku']=='PAD-CLUB')
        self.assertEqual(r['stock_variance'],-15)
        self.assertIsNone(r['excess_value_usd'])
    def test_oos_censored(self):
        r=next(r for r in self.r['retail'] if r['channel']=='NZ Pharmacy' and r['sku']=='PAD-STD')
        self.assertIsNone(r['excess_units']);self.assertTrue(r['demand_censored'])

class TestDecisionDetail(unittest.TestCase):
    def test_added_supply_and_allocation_conserve(self):
        r=build()
        self.assertEqual(r['recommended']['selected_supply_units'],900)
        self.assertEqual(r['recommended']['incremental_remaining_units'],150)
        club=next(x for x in r['options'] if x['option_id']=='010')
        self.assertEqual(club['cost_per_incremental_unit_usd'],4.8)
        self.assertEqual(club['incremental_remaining_units'],100)
    def test_sensitivity(self):
        r=build()
        self.assertEqual([x['conditional_net_contribution_usd'] for x in r['sensitivity']],[-750,250,1250,2250])
