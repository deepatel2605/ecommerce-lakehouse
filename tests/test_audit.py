import unittest
from src.audit import audit, amount, ROOT


class AuditTests(unittest.TestCase):
    def test_sample(self):
        result = audit(ROOT/'data/sample')
        self.assertEqual((result['lines'],result['duplicates'],result['net_inr']), (2,1,1688))

    def test_unknown_currency(self):
        with self.assertRaises(KeyError):
            amount(dict(quantity='1',unit_price='10',discount_pct='0%',tax_amount='0',unit_price_currency='XXX'))

    def test_fractional_discount(self):
        self.assertEqual(amount(dict(quantity='Two',unit_price='$5.10',discount_pct='10%',
                                     tax_amount='1',unit_price_currency='INR')), 10)
