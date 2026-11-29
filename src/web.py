"""A small browser interface for managing named warehouses.

Run with ``python src/web.py`` and open http://localhost:8000.
"""

from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from math import isfinite
from urllib.parse import parse_qs

from varasto import Varasto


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
        turvallinen_nimi = escape(nimi, quote=True)
        rivit.append(
            f"""<article class="warehouse">
  <div class="warehouse-heading">
    <div><h2>{escape(nimi)}</h2>
      <p class="capacity">Varastossa <strong>{varasto.saldo:g}</strong> /
      {varasto.tilavuus:g} yksikköä</p>
    </div>
    <span class="remaining">Vapaata tilaa {varasto.paljonko_mahtuu():g}</span>
  </div>
  <div class="actions">
    <form method="post">
      <input type="hidden" name="toiminto" value="lisaa">
      <input type="hidden" name="nimi" value="{turvallinen_nimi}">
      <label>Lisää määrä
        <input type="number" name="maara" min="0.01" step="any" required>
      </label>
      <button type="submit">Lisää varastoon</button>
    </form>
    <form method="post">
      <input type="hidden" name="toiminto" value="ota">
      <input type="hidden" name="nimi" value="{turvallinen_nimi}">
      <label>Poista määrä
        <input type="number" name="maara" min="0.01" step="any" required>
      </label>
      <button class="secondary" type="submit">Poista varastosta</button>
    </form>
  </div>
</article>"""
        )

    if not rivit:
        rivit.append('<p class="empty">Varastoja ei ole vielä luotu.</p>')

    return f"""<!doctype html>
<html lang="fi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Varastot</title>
  <style>
    :root {{ color-scheme: light; font-family: system-ui, sans-serif;
      color: #182230; }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: #f3f6f8; }}
    header {{ padding: 2.5rem max(1.25rem, calc((100% - 900px) / 2));
      color: white; background: #145b52; }}
    header h1 {{ margin: 0 0 .4rem; }}
    header p {{ margin: 0; color: #d6ece7; }}
    main {{ width: min(900px, calc(100% - 2rem)); margin: 2rem auto; }}
    section, .warehouse {{ padding: 1.25rem; border: 1px solid #dce3e8;
      border-radius: 12px; background: white; }}
    section {{ margin-bottom: 1.5rem; }}
    h2 {{ margin: 0; font-size: 1.2rem; }}
    form {{ display: flex; flex-wrap: wrap; align-items: end; gap: .75rem; }}
    label {{ display: grid; gap: .35rem; font-size: .9rem; }}
    input {{ width: 100%; min-width: 150px; padding: .65rem;
      border: 1px solid #aebbc4; border-radius: 6px; font: inherit; }}
    button {{ padding: .7rem 1rem; border: 0; border-radius: 6px;
      color: white; background: #145b52; font: inherit; font-weight: 650;
      cursor: pointer; }}
    button:hover {{ background: #0d473f; }}
    button.secondary {{ color: #145b52; background: #e6f1ef; }}
    .warehouse {{ margin: 1rem 0; }}
    .warehouse-heading {{ display: flex; justify-content: space-between;
      align-items: center; gap: 1rem; margin-bottom: 1rem; }}
    .capacity {{ margin: .35rem 0 0; color: #53616d; }}
    .remaining {{ color: #53616d; white-space: nowrap; }}
    .actions {{ display: flex; flex-wrap: wrap; gap: 1.5rem; }}
    .actions form {{ flex: 1 1 320px; padding-top: 1rem;
      border-top: 1px solid #edf0f2; }}
    .success, .error, .empty {{ padding: .8rem 1rem;
      border-radius: 8px; }}
    .success {{ color: #145b52; background: #e6f1ef; }}
    .error {{ color: #9d2828; background: #fff0ef; }}
    .empty {{ color: #53616d; background: white; }}
    @media (max-width: 520px) {{ .warehouse-heading {{ align-items: start;
      flex-direction: column; }} .actions form {{ align-items: stretch; }}
      .actions button {{ width: 100%; }} }}
  </style>
</head>
<body>
  <header><h1>Varastot</h1>
    <p>Luo varastoja ja hallitse niiden sisältöä.</p></header>
  <main>
    {ilmoitus}
    <section aria-labelledby="create-heading">
      <h2 id="create-heading">Luo uusi varasto</h2>
      <form method="post">
        <input type="hidden" name="toiminto" value="luo">
        <label>Varaston nimi
          <input type="text" name="nimi" maxlength="100" required>
        </label>
        <label>Tilavuus
          <input type="number" name="tilavuus" min="0.01" step="any" required>
        </label>
        <button type="submit">Luo varasto</button>
      </form>
    </section>
    <section aria-labelledby="warehouses-heading">
      <h2 id="warehouses-heading">Varastot ja niiden kapasiteetit</h2>
      {''.join(rivit)}
    </section>
  </main>
</body>
</html>"""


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
