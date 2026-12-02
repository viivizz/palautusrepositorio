
from tuomari import Tuomari


class KiviPaperiSakset:
    def __init__(self):
        self.tuomari = Tuomari()

    def pelaa(self):
        tuomari = self.tuomari

        ekan_siirto = self._ensimmaisen_siirto()
        tokan_siirto = self._toisen_siirto(ekan_siirto)
        self._ilmoita_toisen_siirto(tokan_siirto)

        while self._onko_ok_siirto(ekan_siirto) and self._onko_ok_siirto(tokan_siirto):
            tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)
            print(tuomari)

            ekan_siirto = self._ensimmaisen_siirto()
            tokan_siirto = self._toisen_siirto(ekan_siirto)
            self._ilmoita_toisen_siirto(tokan_siirto)

        print("Kiitos!")
        print(tuomari)

    def pelaa_kierros(self, ekan_siirto, tokan_siirto=None):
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
