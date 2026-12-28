import unittest
from unittest.mock import patch

import build


class PriceTests(unittest.TestCase):
    def check_prices(self, price=299, fee=39, limit=500, set_price=549, jbs=350):
        row = dict(brand="Boom Butik", boom=True, price=f"{price} kr.", price_num=price, shipping_num=fee,
                   shipping="39 kr. til pakkeshop, gratis fra 500 kr.")
        other = dict(brand="JBS", price=f"{jbs} kr.", price_num=jbs)
        site = dict(description="Bukser 299 kr.", llms_facts=[
            "Boom Butik Bomuldsbukser 299 kr.", "Boom Butik Pyjamassæt 549 kr."])
        boom = dict(price=price, shipping_short=row["shipping"], set_price=set_price,
                    free_shipping_from=limit)
        guide = ("<tr><td>Boom Butik Bomuldsbukser</td><td>299 kr.</td><td>39 kr.</td>"
                 "<td><b>338 kr.</b></td><td>Retur 39 kr.</td></tr>")
        pages = {"billige-pyjamasbukser": {"body": guide},
                 "index": {"quick_answer": "Laveste pris i sammenligningen"},
                 "pyjamas-til-par": {"body": "To par giver gratis fragt"}}
        errors = []
        with patch.multiple(build, BOOM=boom, BRANDS={"rows": [row, other]},
                            SITE=site, BY_SLUG=pages, errors=errors):
            build.validate_boom_price()
        return " ".join(errors)

    def test_normal(self):
        self.assertEqual(self.check_prices(), "")

    def test_stale_copy(self):
        self.assertIn("total", self.check_prices(price=329))
        self.assertIn("shipping_short", self.check_prices(fee=49))
        self.assertIn("Pyjamassæt", self.check_prices(set_price=599))

    def test_shipping_threshold(self):
        self.assertNotIn("To par", self.check_prices(limit=598))
        self.assertIn("To par", self.check_prices(limit=599))

    def test_delivered_price_tie(self):
        self.assertNotIn("billigst", self.check_prices(price=310))
        self.assertIn("billigst", self.check_prices(price=311))
        self.assertIn("billigst", self.check_prices(jbs=338))
