"""A small browser interface for managing named warehouses.

Run with ``python src/web.py`` and open http://localhost:8000.
"""

from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from math import isfinite
from pathlib import Path
from string import Template
from urllib.parse import parse_qs

from varasto import Varasto

SIVUPOHJA = Template(
    (Path(__file__).parent / "index.html").read_text(encoding="utf-8")
)
RIVIPOHJA = Template(
    (Path(__file__).parent / "warehouse.html").read_text(encoding="utf-8")
)


class VarastoSovellus:
    """Keeps the warehouses managed by the web interface in memory."""

    def __init__(self):
        self.varastot = {}

    def luo_varasto(self, nimi, tilavuus):
        nimi = nimi.strip()
        tilavuus = self._luku(tilavuus)
        if not nimi:
            raise ValueError("Anna varastolle nimi.")
        if nimi in self.varastot:
            raise ValueError("Samanniminen varasto on jo olemassa.")
        if tilavuus <= 0:
            raise ValueError("Tilavuuden pitää olla suurempi kuin nolla.")
        self.varastot[nimi] = Varasto(tilavuus)

    def lisaa(self, nimi, maara):
        varasto = self._hae_varasto(nimi)
        maara = self._positiivinen_maara(maara)
        ennen = varasto.saldo
        varasto.lisaa_varastoon(maara)
        return varasto.saldo - ennen

    def ota(self, nimi, maara):
        varasto = self._hae_varasto(nimi)
        maara = self._positiivinen_maara(maara)
        return varasto.ota_varastosta(maara)

    def _hae_varasto(self, nimi):
        try:
            return self.varastot[nimi]
        except KeyError as error:
            raise ValueError("Varastoa ei löytynyt.") from error

    @staticmethod
    def _luku(arvo):
        try:
            luku = float(arvo)
        except (TypeError, ValueError) as error:
            raise ValueError("Anna kelvollinen numero.") from error
        if not isfinite(luku):
            raise ValueError("Anna kelvollinen numero.")
        return luku

    @classmethod
    def _positiivinen_maara(cls, arvo):
        maara = cls._luku(arvo)
        if maara <= 0:
            raise ValueError("Määrän pitää olla suurempi kuin nolla.")
        return maara


def sivu(sovellus, viesti="", virhe=False):
    """Render the complete warehouse page."""
    ilmoitus = ""
    if viesti:
        luokka = "error" if virhe else "success"
        ilmoitus = f'<p class="{luokka}" role="status">{escape(viesti)}</p>'

    rivit = []
    for nimi, varasto in sovellus.varastot.items():
        rivit.append(
            RIVIPOHJA.substitute(
                name=escape(nimi),
                safe_name=escape(nimi, quote=True),
                balance=f"{varasto.saldo:g}",
                capacity=f"{varasto.tilavuus:g}",
                remaining=f"{varasto.paljonko_mahtuu():g}",
            )
        )

    varastot = "".join(rivit) or (
        '<p class="empty">Varastoja ei ole vielä luotu.</p>'
    )
    return SIVUPOHJA.substitute(notification=ilmoitus, warehouses=varastot)


def kasittele_lomake(sovellus, lomake):
    """Apply one submitted operation and return its confirmation."""
    toiminto = _kentta(lomake, "toiminto")
    if toiminto == "luo":
        sovellus.luo_varasto(_kentta(lomake, "nimi"),
                             _kentta(lomake, "tilavuus"))
        return "Varasto luotiin."
    if toiminto == "lisaa":
        lisatty = sovellus.lisaa(_kentta(lomake, "nimi"),
                                 _kentta(lomake, "maara"))
        return f"Varastoon lisättiin {lisatty:g} yksikköä."
    if toiminto == "ota":
        poistettu = sovellus.ota(_kentta(lomake, "nimi"),
                                 _kentta(lomake, "maara"))
        return f"Varastosta poistettiin {poistettu:g} yksikköä."
    raise ValueError("Tuntematon toiminto.")


def _kentta(lomake, avain):
    return lomake.get(avain, [""])[0]


class VarastoHandler(BaseHTTPRequestHandler):
    sovellus = VarastoSovellus()

    def do_GET(self):  # pylint: disable=invalid-name
        self._vastaa(sivu(self.sovellus))

    def do_POST(self):  # pylint: disable=invalid-name
        pituus = int(self.headers.get("Content-Length", "0"))
        lomake = parse_qs(self.rfile.read(pituus).decode("utf-8"))
        try:
            viesti = kasittele_lomake(self.sovellus, lomake)
        except ValueError as error:
            self._vastaa(
                sivu(self.sovellus, str(error), virhe=True), status=400
            )
            return
        self._vastaa(sivu(self.sovellus, viesti))

    def _vastaa(self, sisalto, status=200):
        data = sisalto.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    osoite = ("", 8000)
    print("Varastojen käyttöliittymä: http://localhost:8000")
    HTTPServer(osoite, VarastoHandler).serve_forever()
