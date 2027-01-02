import unittest
from unittest.mock import patch

import build


class PriceTests(unittest.TestCase):
    def check_prices(self, price=299, fee=39, limit=500, set_price=549, jbs=350, *,
                     pair="To par giver gratis fragt", claim="Laveste pris i sammenligningen",
                     omit_reduced=False, delivery=None, home=49, reduced=19, jbs_delivery="Gratis til pakkeshop for dette par",
                     checked_price=350, pack=799, short=None, comparison=None):
        row = dict(brand="Boom Butik", boom=True, price=f"{price} kr.", price_num=price, shipping_num=fee,
                   shipping="39 kr. til pakkeshop, gratis fra 500 kr.")
        other = dict(brand="JBS", price=f"{jbs} kr.", price_num=jbs, shipping=jbs_delivery,
                     shipping_checked_price=checked_price)
        site = dict(description="Bukser 299 kr.", llms_facts=[
            "Boom Butik Bomuldsbukser 299 kr.", "Boom Butik Pyjamassæt 549 kr.",
            "Boom Butiks normale fragt i Danmark: 39 kr. til pakkeshop og 49 kr. hjemlevering "
            "under 500 kr., gratis pakkeshop fra 500 kr., hjemmelevering 19 kr."])
        if omit_reduced:
            site["llms_facts"][-1] = site["llms_facts"][-1].split(", hjemmelevering")[0]
        boom = dict(shirt_price=299, three_pack_price=pack, price=price, shipping_short=short or row["shipping"], set_price=set_price,
                    free_shipping_from=limit, home_delivery=home, home_delivery_from_limit=reduced)
        guide = ("<tr><td>Boom Butik Bomuldsbukser</td><td>299 kr.</td><td>39 kr.</td>"
                 "<td><b>338 kr.</b></td><td>Retur 39 kr.</td></tr>")
        if delivery is not None:
            guide = guide.replace("<td>39 kr.</td>", f"<td>{delivery}</td>").replace("338 kr.", "299 kr.")
        guide += "<tr><td>JBS flonel</td><td>350 kr.</td><td>Gratis til pakkeshop</td><td>350 kr.</td></tr>"
        pages = {"billige-pyjamasbukser": {"body": guide, "quick_answer": claim},
                 "pyjamas-til-par": {"body": pair}}
        if comparison:
            pages["pyjamasbukser-vs-joggingbukser"] = comparison
            boom["sweatpants_price"] = 349
        errors = []
        with patch.multiple(build, BOOM=boom, BRANDS={"rows": [row, other]},
                            SITE=site, BY_SLUG=pages, errors=errors):
            build.validate_boom_price()
        return " ".join(errors)

    def test_shipping_and_comparison(self):
        self.assertIn("JBS-pris", self.check_prices(jbs=399))
        self.assertIn("llms_facts", self.check_prices(omit_reduced=True))
        self.assertIn("heltalsbeløb", self.check_prices(home=True))
        self.assertNotIn("heltalsbeløb", self.check_prices(fee=0))

    def test_normal(self):
        self.assertEqual(self.check_prices(), "")

    def test_stale_copy(self):
        self.assertIn("total", self.check_prices(price=329))
        self.assertIn("shipping_short", self.check_prices(fee=49))
        self.assertIn("Pyjamassæt", self.check_prices(set_price=599))

    def test_shipping_threshold(self):
        self.assertNotIn("To par", self.check_prices(limit=598))
        self.assertIn("To par", self.check_prices(limit=599))

    def test_shipping_changes_purchase_advice(self):
        self.assertIn("ét par", self.check_prices(limit=299, delivery="Gratis"))
        self.assertNotIn("ét par", self.check_prices(limit=300))
        self.assertIn("sæt og løse dele", self.check_prices(limit=550))
        self.assertIn("sæt og løse dele", self.check_prices(limit=598, fee=50))
        self.assertNotIn("sæt og løse dele", self.check_prices(limit=549))
        self.assertNotIn("sæt og løse dele", self.check_prices(limit=599))
        self.assertIn("trepakken", self.check_prices(limit=597, pack=570, set_price=597))
        self.assertNotIn("trepakken", self.check_prices(limit=597, pack=597))

    def test_pack_saving_after_pickup_shipping(self):
        # Three singles reach free shipping at 897. The pack still costs 39 to ship.
        for pack in (858, 859):
            self.assertIn("trepakken", self.check_prices(limit=897, pack=pack, pair=""))
        self.assertNotIn("trepakken", self.check_prices(limit=897, pack=857, pair=""))
        self.assertNotIn("trepakken", self.check_prices(limit=898, pack=859, pair=""))

    def test_delivered_price_tie(self):
        self.assertNotIn("billigst", self.check_prices(price=310))
        self.assertIn("billigst", self.check_prices(price=311))
        self.assertIn("billigst", self.check_prices(jbs=338))

    def test_shipping_fact(self):
        self.assertIn("llms_facts", self.check_prices(fee=49))
        self.assertIn("llms_facts", self.check_prices(limit=600))
        self.assertIn("llms_facts", self.check_prices(home=55))
        self.assertIn("llms_facts", self.check_prices(reduced=20))

    def test_numeric_pair_in_cta(self):
        self.assertIn("To par", self.check_prices(limit=600, pair="2 par 598 kr. med gratis fragt"))

    def test_quick_answer_tie(self):
        claim = "De billigste pyjamasbukser i 100 % bomuld i denne sammenligning er Boom Butiks"
        self.assertIn("billigst", self.check_prices(price=311, claim=claim))
        self.assertNotIn("billigst", self.check_prices(price=310, claim=claim))
        self.assertIn("JBS", self.check_prices(jbs_delivery="Gratis til pakkeshop fra 351 kr."))

    def test_jbs_delivery_applies_only_to_checked_price(self):
        self.assertNotIn("JBS-fragt", self.check_prices())
        self.assertIn("JBS-fragt", self.check_prices(checked_price=349))
        self.assertIn("JBS-fragt", self.check_prices(checked_price=None))

    def test_free_shipping_table(self):
        for text in ("Gratis", "Gratis fra 299 kr.", "0 kr."):
            self.assertNotIn("total", self.check_prices(limit=299, delivery=text))
        for text in ("Gratis fra 300 kr.", "299 kr.", "ukendt"):
            self.assertIn("total", self.check_prices(limit=299, delivery=text))

    def test_article_amounts(self):
        boom = dict(price=30, home_delivery=9, home_delivery_from_limit=3, set_price=51, shirt_price=27, sweatpants_price=37,
                    three_pack_price=77, return_fee=6, free_shipping_from=40)
        rows = [dict(boom=True, brand="Boom", shipping_num=5),
                dict(brand="JBS", return_fee=8, price_num=44)]
        keys = "pair two three_pack set two_sets separate saving sweatpants return_fee limit shipping total jbs shipping_fee home home_reduced jbs_return"
        text = " ".join("{{KR:" + name + "}}" for name in keys.split())
        amounts = [30, 60, 77, 51, 102, 57, 6, 37, 6, 40, 5, 35, 44, 5, 9, 3, 8]
        self.assertEqual(build.price_text(text, boom, rows), " ".join(f"{n} kr." for n in amounts))
        boom["free_shipping_from"] = 30
        self.assertEqual(build.price_text("{{KR:total}}", boom, rows), "30 kr.")
        self.assertEqual(build.price_text("{{KR:two_sets}}", dict(boom, price=299, shirt_price=299, set_price=549), rows), "1.098 kr.")
        boom["set_price"] = 57
        with self.assertRaises(ValueError):
            build.price_text("{{KR:saving}}", boom, rows)

    def test_free_shipping_campaign(self):
        self.assertNotIn("total", self.check_prices(fee=0, delivery="Gratis"))

    def test_zero_normal_fee_conflicts_with_threshold(self):
        errors = self.check_prices(fee=0, delivery="Gratis", short="0 kr. under 500 kr.")
        self.assertIn("gratis normalfragt", errors)

    def test_facts_box_amounts(self):
        boom = dict(price=1299, free_shipping_from=1500, return_days=100, gsm=150)
        with patch.object(build, "BOOM", boom):
            facts = build.facts_box()
        self.assertIn("1.299 kr.", facts)
        self.assertIn("1.500 kr.", facts)

    def test_delivery_wording_and_pack_discount(self):
        pair = "To par koster 598 kr., og fragten til pakkeshop er gratis."
        self.assertIn("To par", self.check_prices(limit=599, pair=pair))
        self.assertNotIn("To par", self.check_prices(limit=598, pair=pair))
        self.assertIn("gratis normalfragt", self.check_prices(fee=0))
        self.assertIn("ét par", self.check_prices(limit=299, claim="plus normalt 0 kr."))
        self.assertIn("pakkerabat", self.check_prices(pack=897))
        self.assertNotIn("pakkerabat", self.check_prices(pack=896))

    def test_comparison_metadata_and_gift_price(self):
        comparison = {"description": "Sammenlign to par til 299 kr.", "quick_answer": "Priserne varierer."}
        self.assertIn("sammenligningen", self.check_prices(comparison=comparison))
        self.assertIn("dyrere", self.check_prices(set_price=299))

    def test_card_and_mobile_use_danish_currency(self):
        with patch.dict(build.BOOM, price=1299):
            self.assertIn("1.299 kr.", build.product_card("index"))
            self.assertIn("1.299 kr.", build.footer("index"))
