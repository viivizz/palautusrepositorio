import unittest

from web import PELIT, app


class WebGameTests(unittest.TestCase):
    def setUp(self):
        PELIT.clear()
        app.config["TESTING"] = True
        self.client = app.test_client()

    def tearDown(self):
        PELIT.clear()

    def _aloita_peli(self, pelimuoto):
        return self.client.post(
            "/uusi-peli",
            data={"pelimuoto": pelimuoto},
            follow_redirects=True,
        )

    def test_pelaaja_vastaan_pelaaja_kirjaa_kierroksen(self):
        self._aloita_peli("a")
        response = self.client.post(
            "/pelaa",
            data={"ekan_siirto": "k", "tokan_siirto": "s"},
            follow_redirects=True,
        )

        self.assertIn("Pelaaja 1", response.get_data(as_text=True))
        with self.client.session_transaction() as browser_session:
            peli_id = browser_session["peli_id"]
        self.assertEqual(1, PELIT[peli_id].peli.tuomari.ekan_pisteet)

    def test_tekoalytilat_sailyvat_kierrosten_valilla(self):
        self._aloita_peli("c")
        self.client.post("/pelaa", data={"ekan_siirto": "s"})
        response = self.client.post(
            "/pelaa",
            data={"ekan_siirto": "p"},
            follow_redirects=True,
        )

        with self.client.session_transaction() as browser_session:
            peli_id = browser_session["peli_id"]
        pelitila = PELIT[peli_id]

        self.assertEqual(["s", "p"], pelitila.peli._tekoaly._muisti[:2])
        self.assertEqual(2, len(pelitila.kierrokset))
        self.assertIn("2", response.get_data(as_text=True))

    def test_tavallinen_tekoaly_pelaa_useita_kierroksia(self):
        self._aloita_peli("b")
        self.client.post("/pelaa", data={"ekan_siirto": "k"})
        self.client.post("/pelaa", data={"ekan_siirto": "p"})

        with self.client.session_transaction() as browser_session:
            peli_id = browser_session["peli_id"]
        pelitila = PELIT[peli_id]

        self.assertEqual(2, pelitila.peli.tuomari.tokan_pisteet)
        self.assertEqual(2, len(pelitila.kierrokset))

    def test_virheellinen_siirto_ei_kirjaa_kierrosta(self):
        self._aloita_peli("b")
        response = self.client.post(
            "/pelaa",
            data={"ekan_siirto": "x"},
            follow_redirects=True,
        )

        with self.client.session_transaction() as browser_session:
            peli_id = browser_session["peli_id"]
        pelitila = PELIT[peli_id]

        self.assertEqual([], pelitila.kierrokset)
        self.assertEqual(0, pelitila.peli.tuomari.ekan_pisteet)
        self.assertIn("siirron pitää olla", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
