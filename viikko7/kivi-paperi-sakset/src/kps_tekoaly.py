
from kivi_paperi_sakset import KiviPaperiSakset
from tekoaly import Tekoaly


class KPSTekoaly(KiviPaperiSakset):
    def __init__(self):
        super().__init__()
        self._tekoaly = Tekoaly()

    def _toisen_siirto(self, _ensimmaisen_siirto, tokan_siirto=None):
        tokan_siirto = self._tekoaly.anna_siirto()

        return tokan_siirto

    def _ilmoita_toisen_siirto(self, tokan_siirto):
        print(f"Tietokone valitsi: {tokan_siirto}")
