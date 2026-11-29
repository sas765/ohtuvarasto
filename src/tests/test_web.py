import unittest

from web import VarastoSovellus, sivu


class TestVarastoSovellus(unittest.TestCase):
    def setUp(self):
        self.sovellus = VarastoSovellus()

    def test_luo_useita_varastoja_eri_tilavuuksilla(self):
        self.sovellus.luo_varasto("Mehu", "10")
        self.sovellus.luo_varasto("Olut", "25")

        self.assertEqual(self.sovellus.varastot["Mehu"].tilavuus, 10)
        self.assertEqual(self.sovellus.varastot["Olut"].tilavuus, 25)

    def test_lisaa_ja_poistaa_tavaraa(self):
        self.sovellus.luo_varasto("Mehu", "10")

        self.assertEqual(self.sovellus.lisaa("Mehu", "8"), 8)
        self.assertEqual(self.sovellus.ota("Mehu", "3"), 3)
        self.assertEqual(self.sovellus.varastot["Mehu"].saldo, 5)

    def test_lisays_ei_ylita_varaston_tilavuutta(self):
        self.sovellus.luo_varasto("Mehu", "10")

        self.assertEqual(self.sovellus.lisaa("Mehu", "12"), 10)
        self.assertEqual(self.sovellus.varastot["Mehu"].saldo, 10)

    def test_hylkaa_tyhan_nimen_tai_paallekkaisen_varaston(self):
        with self.assertRaises(ValueError):
            self.sovellus.luo_varasto("  ", "10")
        self.sovellus.luo_varasto("Mehu", "10")

        with self.assertRaises(ValueError):
            self.sovellus.luo_varasto("Mehu", "20")

    def test_varastolista_nayttaa_kapasiteetin_ja_suojaa_html_nimen(self):
        self.sovellus.luo_varasto("<Mehu>", "10")

        html = sivu(self.sovellus)

        self.assertIn("&lt;Mehu&gt;", html)
        self.assertIn("10 yksikköä", html)


if __name__ == "__main__":
    unittest.main()
