import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from peli_tehdas import luo_peli
from web import PELIT, app


class GameEndTests(unittest.TestCase):
    @staticmethod
    def _kirjaa_voitto(peli, voittaja):
        if voittaja == "eka":
            peli.pelaa_kierros("k", "s")
        else:
            peli.pelaa_kierros("s", "k")

    def test_molemmat_pelaajat_voittavat_kaikissa_pelimuodoissa(self):
        testitapaukset = (
            ("a", [("k", "s")] * 3, "eka", (3, 0)),
            ("a", [("s", "k")] * 3, "toka", (0, 3)),
            (
                "b",
                [("s", None), ("k", None), ("p", None)],
                "eka",
                (3, 0),
            ),
            (
                "b",
                [("k", None), ("p", None), ("s", None)],
                "toka",
                (0, 3),
            ),
            (
                "c",
                [("s", None), ("k", None), ("s", None), ("s", None), ("s", None)],
                "eka",
                (3, 1),
            ),
            ("c", [("k", None)] * 4, "toka", (0, 3)),
        )

        for pelimuoto, siirrot, voittaja, pisteet in testitapaukset:
            with self.subTest(pelimuoto=pelimuoto, voittaja=voittaja):
                peli = luo_peli(pelimuoto)

                for eka, toka in siirrot:
                    peli.pelaa_kierros(eka, toka)
                    if peli.peli_paattynyt:
                        break

                self.assertTrue(peli.peli_paattynyt)
                self.assertEqual(voittaja, peli.voittaja)
                self.assertEqual(
                    pisteet,
                    (peli.tuomari.ekan_pisteet, peli.tuomari.tokan_pisteet),
                )
                with self.assertRaisesRegex(ValueError, "Peli on jo päättynyt"):
                    peli.pelaa_kierros("k", "s")

    def test_voittoraja_ja_johtoehto(self):
        testitapaukset = (
            ("3-0 päättyy", ["eka"] * 3, (3, 0), True, None, (3, 0), "eka"),
            ("3-1 päättyy", ["eka", "eka", "toka", "eka"], (3, 1), True, None, (3, 1), "eka"),
            ("3-2 jatkuu", ["eka", "toka", "eka", "toka", "eka"], (3, 2), False, "eka", (4, 2), "eka"),
            ("4-3 jatkuu", ["eka", "toka", "eka", "toka", "eka", "toka", "eka"], (4, 3), False, "eka", (5, 3), "eka"),
            ("4-2 päättyy", ["eka", "toka", "eka", "toka", "eka", "eka"], (4, 2), True, None, (4, 2), "eka"),
            ("0-3 päättyy", ["toka"] * 3, (0, 3), True, None, (0, 3), "toka"),
            ("1-3 päättyy", ["toka", "toka", "eka", "toka"], (1, 3), True, None, (1, 3), "toka"),
            ("2-3 jatkuu", ["eka", "toka", "eka", "toka", "toka"], (2, 3), False, "toka", (2, 4), "toka"),
            ("3-4 jatkuu", ["eka", "toka", "eka", "toka", "toka", "eka", "toka"], (3, 4), False, "toka", (3, 5), "toka"),
            ("2-4 päättyy", ["eka", "toka", "eka", "toka", "toka", "toka"], (2, 4), True, None, (2, 4), "toka"),
        )

        for nimi, voittajat, valipisteet, paattynyt, lisavoittaja, loppupisteet, voittaja in testitapaukset:
            with self.subTest(tilanne=nimi):
                peli = luo_peli("a")
                for era in voittajat:
                    self._kirjaa_voitto(peli, era)

                self.assertEqual(
                    valipisteet,
                    (peli.tuomari.ekan_pisteet, peli.tuomari.tokan_pisteet),
                )
                self.assertEqual(paattynyt, peli.peli_paattynyt)
                self.assertEqual(voittaja if paattynyt else None, peli.voittaja)

                if lisavoittaja:
                    self._kirjaa_voitto(peli, lisavoittaja)
                    self.assertTrue(peli.peli_paattynyt)
                    self.assertEqual(voittaja, peli.voittaja)
                    self.assertEqual(
                        loppupisteet,
                        (peli.tuomari.ekan_pisteet, peli.tuomari.tokan_pisteet),
                    )

    def test_tasapelit_eivat_kerry_voitoiksi(self):
        peli = luo_peli("a")
        for voittaja in ("eka", "eka", "toka"):
            self._kirjaa_voitto(peli, voittaja)
        for _ in range(6):
            peli.pelaa_kierros("p", "p")

        self.assertFalse(peli.peli_paattynyt)
        self.assertEqual((2, 1), (peli.tuomari.ekan_pisteet, peli.tuomari.tokan_pisteet))
        peli.pelaa_kierros("k", "s")
        self.assertEqual("eka", peli.voittaja)

    def test_komentorivipeli_ei_kysy_seuraavaa_kierrosta_ratkaisun_jalkeen(self):
        peli = luo_peli("a")
        syotteet = ["k", "s", "k", "s", "s", "k", "k", "s"]

        with patch("builtins.input", side_effect=syotteet) as syota, redirect_stdout(io.StringIO()):
            peli.pelaa()

        self.assertEqual(8, syota.call_count)
        self.assertTrue(peli.peli_paattynyt)
        self.assertEqual((3, 1), (peli.tuomari.ekan_pisteet, peli.tuomari.tokan_pisteet))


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
        siirrot = (("k", "s"), ("k", "s"), ("s", "k"), ("k", "s"))
        for eka, toka in siirrot:
            response = self.client.post(
                "/pelaa",
                data={"ekan_siirto": eka, "tokan_siirto": toka},
                follow_redirects=True,
            )

        html = response.get_data(as_text=True)
        self.assertRegex(html, r'<span class="score-label">Pelaaja 1</span>\s*<strong>3</strong>')
        self.assertRegex(html, r'<span class="score-label">Pelaaja 2</span>\s*<strong>1</strong>')
        self.assertNotIn('action="/pelaa"', html)

        response = self.client.post(
            "/pelaa",
            data={"ekan_siirto": "k", "tokan_siirto": "s"},
            follow_redirects=True,
        )
        self.assertIn("Peli on jo päättynyt.", response.get_data(as_text=True))
        with self.client.session_transaction() as browser_session:
            peli_id = browser_session["peli_id"]
        self.assertEqual((3, 1), (
            PELIT[peli_id].peli.tuomari.ekan_pisteet,
            PELIT[peli_id].peli.tuomari.tokan_pisteet,
        ))

    def test_web_peli_jatkuu_tilanteessa_3_2_ja_paattyy_tilanteessa_4_2(self):
        self._aloita_peli("a")
        siirrot = (("k", "s"), ("s", "k"), ("k", "s"), ("s", "k"), ("k", "s"))
        for eka, toka in siirrot:
            response = self.client.post(
                "/pelaa",
                data={"ekan_siirto": eka, "tokan_siirto": toka},
                follow_redirects=True,
            )

        html = response.get_data(as_text=True)
        self.assertRegex(html, r'<span class="score-label">Pelaaja 1</span>\s*<strong>3</strong>')
        self.assertRegex(html, r'<span class="score-label">Pelaaja 2</span>\s*<strong>2</strong>')
        self.assertIn('action="/pelaa"', html)

        response = self.client.post(
            "/pelaa",
            data={"ekan_siirto": "k", "tokan_siirto": "s"},
            follow_redirects=True,
        )
        html = response.get_data(as_text=True)
        self.assertRegex(html, r'<span class="score-label">Pelaaja 1</span>\s*<strong>4</strong>')
        self.assertRegex(html, r'<span class="score-label">Pelaaja 2</span>\s*<strong>2</strong>')
        self.assertNotIn('action="/pelaa"', html)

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
