import copy,json,unittest
from pathlib import Path
from model import simulate
D=json.loads((Path(__file__).parents[1]/'data/scenario.json').read_text())
class TestAllocation(unittest.TestCase):
    def test_stock_not_double_counted(self):
        for s in D['scenarios']:
            result=simulate(D,s)
            for p in result['inventory']:
                self.assertEqual(p['supply'],p['reserve']+p['allocated']+p['end_available']+p['future_supply'])
                self.assertGreaterEqual(p['end_available'],0)
    def test_document_hold(self):
        for s in D['scenarios']:
            order=next(x for x in simulate(D,s)['orders'] if x['id']=='PO-007')
            self.assertEqual(order['allocated'],0)
            self.assertEqual(order['status'],'Docs hold')
    def test_ready_equals_full(self):
        for s in D['scenarios']:
            for r in simulate(D,s)['orders']:
                self.assertEqual(r['qty'],r['allocated']+r['unfilled'])
                self.assertEqual(r['status']=='Ready',r['unfilled']==0)
    def test_recovery_improves(self):
        a,b,c=[simulate(D,s)['metrics'] for s in D['scenarios']]
        self.assertGreater(b['allocated'],a['allocated'])
        self.assertLess(c['fill_rate'],b['fill_rate'])
        self.assertEqual(b['incremental_cost_usd'],2950)
    def test_sku_pack_not_interchangeable(self):
        d=copy.deepcopy(D);d['products'][0]['opening']=100000
        a=simulate(D,D['scenarios'][0]);b=simulate(d,D['scenarios'][0])
        self.assertEqual([r['allocated'] for r in a['orders'] if r['sku']=='PAD-CLUB'],[r['allocated'] for r in b['orders'] if r['sku']=='PAD-CLUB'])
    def test_late_supply_not_early(self):
        d=copy.deepcopy(D)
        for s in d['supply']:s['day']=99
        r=simulate(d,D['scenarios'][0])
        self.assertTrue(all('Factory' not in x['sources'] for x in r['orders']))
if __name__=='__main__':unittest.main()
