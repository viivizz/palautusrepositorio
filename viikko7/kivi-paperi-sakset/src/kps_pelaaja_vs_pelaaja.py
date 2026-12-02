from kivi_paperi_sakset import KiviPaperiSakset


class KPSPelaajaVsPelaaja(KiviPaperiSakset):
    def _toisen_siirto(self, _ensimmaisen_siirto, tokan_siirto=None):
        if tokan_siirto is None:
            return input("Toisen pelaajan siirto: ")
        return tokan_siirto
