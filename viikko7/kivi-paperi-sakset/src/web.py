import os
import secrets
import time
from dataclasses import dataclass, field
from threading import Lock

from flask import Flask, flash, redirect, render_template, request, session, url_for

from kivi_paperi_sakset import KiviPaperiSakset
from peli_tehdas import luo_peli


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)

PELIMUODOT = {
    "a": "Pelaaja vastaan pelaaja",
    "b": "Tavallinen tekoäly",
    "c": "Parannettu tekoäly",
}
PELIT: dict[str, "Pelitila"] = {}
PELITILA_VANHENEE = 60 * 60


@dataclass
class Pelitila:
    peli: KiviPaperiSakset
    pelimuoto: str
    kierrokset: list[tuple[str, str]] = field(default_factory=list)
    viimeksi_kaytetty: float = field(default_factory=time.monotonic)
    lukko: Lock = field(default_factory=Lock)


def _hae_pelitila() -> Pelitila | None:
    peli_id = session.get("peli_id")
    pelitila = PELIT.get(peli_id)
    if pelitila is not None:
        pelitila.viimeksi_kaytetty = time.monotonic()
    return pelitila


def _siivoa_vanhentuneet_pelit():
    nyt = time.monotonic()
    vanhentuneet = [
        peli_id
        for peli_id, pelitila in PELIT.items()
        if nyt - pelitila.viimeksi_kaytetty > PELITILA_VANHENEE
    ]
    for peli_id in vanhentuneet:
        del PELIT[peli_id]


@app.get("/")
def etusivu():
    pelitila = _hae_pelitila()
    return render_template(
        "index.html",
        pelitila=pelitila,
        pelimuodot=PELIMUODOT,
        siirrot=(("k", "Kivi"), ("p", "Paperi"), ("s", "Sakset")),
    )


@app.post("/uusi-peli")
def uusi_peli():
    pelimuoto = request.form.get("pelimuoto", "")
    if pelimuoto not in PELIMUODOT:
        flash("Valitse jokin tarjolla olevista pelimuodoista.", "virhe")
        return redirect(url_for("etusivu"))

    peli = luo_peli(pelimuoto)
    if peli is None:
        flash("Pelin luominen epäonnistui.", "virhe")
        return redirect(url_for("etusivu"))

    _siivoa_vanhentuneet_pelit()
    vanha_peli_id = session.get("peli_id")
    if vanha_peli_id is not None:
        PELIT.pop(vanha_peli_id, None)

    peli_id = secrets.token_urlsafe(24)
    PELIT[peli_id] = Pelitila(peli=peli, pelimuoto=pelimuoto)
    session["peli_id"] = peli_id
    return redirect(url_for("etusivu"))


@app.post("/pelaa")
def pelaa_kierros():
    pelitila = _hae_pelitila()
    if pelitila is None:
        session.pop("peli_id", None)
        flash("Peliä ei löytynyt. Aloita uusi peli.", "virhe")
        return redirect(url_for("etusivu"))

    ekan_siirto = request.form.get("ekan_siirto", "")
    tokan_siirto = request.form.get("tokan_siirto")

    try:
        with pelitila.lukko:
            kierros = pelitila.peli.pelaa_kierros(ekan_siirto, tokan_siirto)
            pelitila.kierrokset.append(kierros)
    except ValueError as virhe:
        flash(str(virhe), "virhe")

    return redirect(url_for("etusivu"))


@app.post("/lopeta")
def lopeta_peli():
    peli_id = session.pop("peli_id", None)
    if peli_id is not None:
        PELIT.pop(peli_id, None)
    flash("Peli päätetty. Voit aloittaa uuden pelin.", "info")
    return redirect(url_for("etusivu"))


if __name__ == "__main__":
    app.run()
