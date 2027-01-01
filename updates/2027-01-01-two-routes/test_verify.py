import unittest
from verify import read,verify

class ReceiptChecks(unittest.TestCase):
    def setUp(self):
        self.d=read()
        self.a,self.b=self.d['deposits']
        self.p,self.q=self.d['payments']

    def test_order_independent(self):
        ref=verify(self.d)
        self.d['payments'].reverse()
        self.b['logs'].reverse()
        self.assertEqual(verify(self.d),ref)

    def reject(self):
        with self.assertRaises(ValueError):
            verify(self.d)

    def test_crossed_references(self):
        self.p['reference'],self.q['reference']=self.q['reference'],self.p['reference']
        self.reject()

    def test_duplicate(self):
        self.p['reference']=self.q['reference']
        self.reject()

    def test_missing(self):
        self.d['deposits'].pop()
        self.reject()

    def test_failed(self):
        self.q['success']=0
        self.reject()

    def test_changed_token_amount(self):
        self.b['logs'][0]['data']=hex(int(self.b['logs'][0]['data'],16)+1)
        self.reject()

    def test_wrong_recipient(self):
        self.p['recipient']=self.q['sender']
        self.reject()

    def test_wrong_sender(self):
        self.p['sender']=self.q['recipient']
        self.reject()

    def test_balance_mismatch(self):
        self.d['arbitrum_states'][2]['units']-=1
        self.reject()

    def test_smaller_payment(self):
        self.q['wei']-=1
        self.reject()

if __name__=='__main__':
    unittest.main()
