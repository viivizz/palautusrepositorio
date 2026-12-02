
from kivi_paperi_sakset import KiviPaperiSakset
from tekoaly_parannettu import TekoalyParannettu


class KPSParempiTekoaly(KiviPaperiSakset):
    def __init__(self):
        super().__init__()
        self._tekoaly = TekoalyParannettu(10)

    def _toisen_siirto(self, ensimmaisen_siirto, tokan_siirto=None):
        self._tekoaly.aseta_siirto(ensimmaisen_siirto)

        tokan_siirto = self._tekoaly.anna_siirto()

        return tokan_siirto

    def _ilmoita_toisen_siirto(self, tokan_siirto):
        print(f"Tietokone valitsi: {tokan_siirto}")
