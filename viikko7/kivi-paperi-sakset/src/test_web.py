import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from peli_tehdas import luo_peli
from web import PELIT, app


class GameEndTests(unittest.TestCase):
    def test_peli_paattyy_viiteen_voittoon_molemmilla_pelaajilla_kaikissa_muodoissa(self):
        testitapaukset = (
            ("a", [("k", "s")] * 5, "eka"),
            ("a", [("s", "k")] * 5, "toka"),
            (
                "b",
                [("s", None), ("k", None), ("p", None), ("s", None), ("k", None)],
                "eka",
            ),
            (
                "b",
                [("k", None), ("p", None), ("s", None), ("k", None), ("p", None)],
                "toka",
            ),
            (
                "c",
                [("s", None), ("k", None), ("s", None), ("s", None), ("s", None), ("s", None), ("s", None)],
                "eka",
            ),
            ("c", [("k", None)] * 6, "toka"),
        )

        for pelimuoto, siirrot, voittaja in testitapaukset:
            with self.subTest(pelimuoto=pelimuoto, voittaja=voittaja):
                peli = luo_peli(pelimuoto)

                for eka, toka in siirrot:
                    peli.pelaa_kierros(eka, toka)
                    if peli.peli_paattynyt:
                        break

                self.assertTrue(peli.peli_paattynyt)
                self.assertEqual(voittaja, peli.voittaja)
                self.assertEqual(
                    5,
                    peli.tuomari.ekan_pisteet
                    if voittaja == "eka"
                    else peli.tuomari.tokan_pisteet,
                )
                with self.assertRaisesRegex(ValueError, "Peli on jo päättynyt"):
                    peli.pelaa_kierros("k", "s")

    def test_tasapelit_eivat_kerry_voitoiksi(self):
        peli = luo_peli("a")
        for _ in range(4):
            peli.pelaa_kierros("k", "s")
        for _ in range(6):
            peli.pelaa_kierros("p", "p")

        self.assertFalse(peli.peli_paattynyt)
        peli.pelaa_kierros("k", "s")
        self.assertEqual("eka", peli.voittaja)

    def test_komentorivipeli_ei_kysy_seuraavaa_kierrosta_viidennen_voiton_jalkeen(self):
        peli = luo_peli("a")
        syotteet = ["k", "s"] * 5

        with patch("builtins.input", side_effect=syotteet) as syota, redirect_stdout(io.StringIO()):
            peli.pelaa()

        self.assertEqual(10, syota.call_count)
        self.assertTrue(peli.peli_paattynyt)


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

    def test_web_peli_nayttaa_voittajan_eika_salli_lisakierroksia(self):
        self._aloita_peli("a")
        for _ in range(5):
            response = self.client.post(
                "/pelaa",
                data={"ekan_siirto": "k", "tokan_siirto": "s"},
                follow_redirects=True,
            )

        html = response.get_data(as_text=True)
        self.assertIn("Pelaaja 1 voitti viidellä voitolla!", html)
        self.assertNotIn('action="/pelaa"', html)

        response = self.client.post(
            "/pelaa",
            data={"ekan_siirto": "k", "tokan_siirto": "s"},
            follow_redirects=True,
        )
        self.assertIn("Peli on jo päättynyt.", response.get_data(as_text=True))
        with self.client.session_transaction() as browser_session:
            peli_id = browser_session["peli_id"]
        self.assertEqual(5, PELIT[peli_id].peli.tuomari.ekan_pisteet)

    def test_uusi_peli_nollaa_tilan_kaikissa_pelimuodoissa(self):
        for pelimuoto in ("a", "b", "c"):
            with self.subTest(pelimuoto=pelimuoto):
                self._aloita_peli(pelimuoto)

                if pelimuoto == "a":
                    self.client.post(
                        "/pelaa",
                        data={"ekan_siirto": "k", "tokan_siirto": "s"},
                    )
                else:
                    self.client.post("/pelaa", data={"ekan_siirto": "s"})
                    self.client.post("/pelaa", data={"ekan_siirto": "p"})

                with self.client.session_transaction() as browser_session:
                    vanha_peli_id = browser_session["peli_id"]
                vanha_pelitila = PELIT[vanha_peli_id]
                self.assertTrue(vanha_pelitila.kierrokset)
                self.assertIn("Aloita uusi peli", self.client.get("/").get_data(as_text=True))
                if pelimuoto == "c":
                    self.assertGreater(
                        vanha_pelitila.peli._tekoaly._vapaa_muisti_indeksi,
                        0,
                    )

                response = self.client.post(
                    "/uusi-peli",
                    data={"pelimuoto": pelimuoto},
                    follow_redirects=True,
                )

                with self.client.session_transaction() as browser_session:
                    uusi_peli_id = browser_session["peli_id"]
                uusi_pelitila = PELIT[uusi_peli_id]

                self.assertNotEqual(vanha_peli_id, uusi_peli_id)
                self.assertNotIn(vanha_peli_id, PELIT)
                self.assertEqual([], uusi_pelitila.kierrokset)
                self.assertEqual(0, uusi_pelitila.peli.tuomari.ekan_pisteet)
                self.assertEqual(0, uusi_pelitila.peli.tuomari.tokan_pisteet)
                self.assertNotIn("Viimeisimmät kierrokset", response.get_data(as_text=True))
                if pelimuoto == "c":
                    self.assertEqual(
                        0,
                        uusi_pelitila.peli._tekoaly._vapaa_muisti_indeksi,
                    )


if __name__ == "__main__":
    unittest.main()
