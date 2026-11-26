import copy
import json
from pathlib import Path
import unittest
from receipt import verify, positive_drops

SAMPLE = json.loads(Path(__file__).with_name('public-testnet-sample.json').read_text())['result']
ARGS = dict(expected_hash=SAMPLE['hash'], expected_destination=SAMPLE['tx_json']['Destination'], expected_drops=100_000_000)

class ReceiptTests(unittest.TestCase):
    def check(self, state, result=None, **kw):
        return self.assertEqual(verify(copy.deepcopy(SAMPLE) if result is None else result, **(ARGS|kw)).state,state)
    def test_real_capture(self): self.check('MATCH')
    def test_lowercase_hash(self): self.check('MATCH', expected_hash=SAMPLE['hash'].lower())
    def test_provisional(self): self.check('WAIT', SAMPLE|{'validated':False})
    def test_missing_validation(self): self.check('WAIT', SAMPLE|{'validated':None})
    def test_truthy_not_boolean(self): self.check('WAIT', SAMPLE|{'validated':1})
    def test_missing_lookup(self): self.check('WAIT', {'status':'error','error':'txnNotFound'})
    def test_wrong_network(self): self.check('REVIEW', network='mainnet')
    def test_wrong_hash(self): self.check('REVIEW', SAMPLE|{'hash':'F'*64})
    def test_bad_hash(self): self.check('REVIEW', expected_hash='123')
    def test_wrong_ledger(self): self.check('REVIEW', SAMPLE|{'ledger_index':0})
    def test_missing_ledger_hash(self): self.check('REVIEW', SAMPLE|{'ledger_hash':None})
    def test_wrong_type(self): self.check('REJECT', SAMPLE|{'tx_json':SAMPLE['tx_json']|{'TransactionType':'AccountSet'}})
    def test_tec(self): self.check('REJECT', SAMPLE|{'meta':{'TransactionResult':'tecPATH_DRY','delivered_amount':'100000000'}})
    def test_missing_result_code(self): self.check('REVIEW', SAMPLE|{'meta':{'delivered_amount':'100000000'}})
    def test_wrong_receiver(self): self.check('REJECT', expected_destination='another-test-invoice')
    def test_wrong_tag(self): self.check('REJECT', expected_tag=42)
    def test_tag_zero(self): self.check('MATCH', SAMPLE|{'tx_json':SAMPLE['tx_json']|{'DestinationTag':0}}, expected_tag=0)
    def test_tag_boolean(self): self.check('REVIEW', SAMPLE|{'tx_json':SAMPLE['tx_json']|{'DestinationTag':True}})
    def test_partial_does_not_credit(self): self.check('REVIEW', SAMPLE|{'tx_json':SAMPLE['tx_json']|{'Flags':131072},'meta':SAMPLE['meta']|{'delivered_amount':'10000'}})
    def test_overpayment_review(self): self.check('REVIEW', expected_drops=1)
    def test_missing_delivered_amount(self): self.check('REVIEW', SAMPLE|{'meta':{'TransactionResult':'tesSUCCESS'}})
    def test_unavailable_amount(self): self.check('REVIEW', SAMPLE|{'meta':SAMPLE['meta']|{'delivered_amount':'unavailable'}})
    def test_token_unsupported(self): self.check('REVIEW', SAMPLE|{'meta':SAMPLE['meta']|{'delivered_amount':{'currency':'USD','issuer':'example','value':'100'}}})
    def test_duplicate(self): self.check('DUPLICATE',seen={('testnet', SAMPLE['hash'])})
    def test_duplicate_network_distinct(self): self.check('MATCH',seen={('mainnet', SAMPLE['hash'])})
    def test_bad_drops(self):
        for x in ('0','-1','01','1.0','1e8',' 1','1\n',True,1,{},'9'*100):
            with self.subTest(x=x): self.assertIsNone(positive_drops(x))
    def test_non_integer_invoice(self): self.check('REVIEW', expected_drops=100_000_000.0)

if __name__ == '__main__': unittest.main()
