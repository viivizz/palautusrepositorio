
from tuomari import Tuomari


class KiviPaperiSakset:
    VOITTOJEN_TARVE = 3
    ETUMATKA=2

    def __init__(self):
        self.tuomari = Tuomari()

    def pelaa(self):
        tuomari = self.tuomari

        if self.peli_paattynyt:
            print("Kiitos!")
            print(tuomari)
            return

        ekan_siirto = self._ensimmaisen_siirto()
        tokan_siirto = self._toisen_siirto(ekan_siirto)
        self._ilmoita_toisen_siirto(tokan_siirto)

        while self._onko_ok_siirto(ekan_siirto) and self._onko_ok_siirto(tokan_siirto):
            tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)
            print(tuomari)

            if self.peli_paattynyt:
                break

            ekan_siirto = self._ensimmaisen_siirto()
            tokan_siirto = self._toisen_siirto(ekan_siirto)
            self._ilmoita_toisen_siirto(tokan_siirto)

        print("Kiitos!")
        print(tuomari)

    @property
    def peli_paattynyt(self):
        return self.voittaja is not None

    @property
    def voittaja(self):
        ero = self.tuomari.ekan_pisteet - self.tuomari.tokan_pisteet

        if (self.tuomari.ekan_pisteet >= self.VOITTOJEN_TARVE and ero >= self.ETUMATKA):
            return "eka"

        if (self.tuomari.tokan_pisteet >= self.VOITTOJEN_TARVE and ero <= -self.ETUMATKA):
            return "toka"

        return None

    def pelaa_kierros(self, ekan_siirto, tokan_siirto=None):
        if self.peli_paattynyt:
            raise ValueError("Peli on jo päättynyt.")

        if not self._onko_ok_siirto(ekan_siirto):
            raise ValueError("Ensimmäisen pelaajan siirron pitää olla k, p tai s.")

        tokan_siirto = self._toisen_siirto(ekan_siirto, tokan_siirto)
        if not self._onko_ok_siirto(tokan_siirto):
            raise ValueError("Toisen pelaajan siirron pitää olla k, p tai s.")

        self.tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)
        return ekan_siirto, tokan_siirto

    def _ensimmaisen_siirto(self):
        return input("Ensimmäisen pelaajan siirto: ")

    def _toisen_siirto(self, _ensimmaisen_siirto, _tokan_siirto=None):
        raise Exception("Tämä metodi pitää korvata aliluokassa")

    def _ilmoita_toisen_siirto(self, _tokan_siirto):
        pass

    def _onko_ok_siirto(self, siirto):
        return siirto == "k" or siirto == "p" or siirto == "s"
