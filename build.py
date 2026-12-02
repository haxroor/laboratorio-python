import json
import re
from datetime import date
from html import escape
from pathlib import Path
from shutil import copytree, ignore_patterns, rmtree
from textwrap import indent
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
FORMATO_ANNO = re.compile(r"[0-9]{4}-[0-9]{2}")
SEZIONI_NOTEBOOK = ("lezioni", "esercitazioni")
SEZIONI = (*SEZIONI_NOTEBOOK, "libri", "videocorsi", "strumenti")
COLAB = "https://colab.research.google.com/github/haxroor/laboratorio-python/blob/main"
MESI = ("gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic")


def campo(scheda, nome):
    valore = scheda.get(nome)
    if not isinstance(valore, str) or not valore.strip():
        raise ValueError(f'controlla il campo "{nome}"')
    return valore.strip()


def riga_materiale(scheda, cartella_notebook):
    if not isinstance(scheda, dict):
        raise ValueError("serve una scheda con un titolo")

    titolo = escape(campo(scheda, "titolo"))
    if cartella_notebook is not None:
        file = campo(scheda, "file")
        percorso = cartella_notebook / file
        if not re.fullmatch(r"[a-zA-Z0-9_-]+\.ipynb", file) or not percorso.is_file():
            raise ValueError(f"controlla il nome del file in {cartella_notebook.relative_to(ROOT).as_posix()}/ - {file}")
        percorso_colab = percorso.relative_to(ROOT).as_posix()
        data = date.fromisoformat(campo(scheda, "data"))
        descrizione = escape(campo(scheda, "descrizione"))
        return (
            '  <li>\n'
            f'    <time datetime="{data.isoformat()}"><span class="giorno">{data.day}</span> '
            f'<span class="mese">{MESI[data.month - 1]}</span></time>\n'
            '    <div>\n'
            f'      <h3 class="titolo-notebook">{titolo}</h3>\n'
            f'      <p class="descrizione-notebook">{descrizione}</p>\n'
            '    </div>\n'
            f'    <a class="link-notebook" href="{COLAB}/{percorso_colab}" aria-label="Apri in Colab - {titolo}">Apri in Colab</a>\n'
            '  </li>'
        )

    url = campo(scheda, "url")
    indirizzo = urlsplit(url)
    if indirizzo.scheme != "https" or not indirizzo.hostname:
        raise ValueError("serve un link HTTPS")
    return f'  <li><a href="{escape(url)}">{titolo}</a></li>'


def elenco_materiali(nome, schede, fonte, cartella_notebook=None):
    if not isinstance(schede, list):
        raise ValueError(f'{fonte.relative_to(ROOT).as_posix()} - "{nome}" deve essere un elenco')
    if not schede:
        return '<p class="stato-materiali">Materiali in preparazione.</p>'

    righe = []
    for numero, scheda in enumerate(schede, start=1):
        try:
            righe.append(riga_materiale(scheda, cartella_notebook))
        except ValueError as errore:
            raise ValueError(f"{fonte.relative_to(ROOT).as_posix()} - {nome}, voce {numero} - {errore}") from errore

    classe = "elenco-materiali elenco-notebook" if cartella_notebook is not None else "elenco-materiali"
    return "\n".join([f'<ul class="{classe}" role="list">', *righe, "</ul>"])


def carica_materiali(fonte):
    percorso = fonte.relative_to(ROOT).as_posix()
    try:
        materiali = json.loads(fonte.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as errore:
        raise ValueError(f"{percorso} - controlla il JSON alla riga {errore.lineno}") from errore
    if not isinstance(materiali, dict):
        raise ValueError(f"{percorso} deve contenere un oggetto JSON")
    return materiali


def genera_edizione(anno, modello, link_utili):
    cartella_edizione = ROOT / "edizioni" / anno
    fonte_edizione = cartella_edizione / "materiali.json"
    fonte_link = ROOT / "link-utili.json"

    try:
        materiali = carica_materiali(fonte_edizione)
    except FileNotFoundError:
        materiali = {}
    pagina = modello.replace("{{anno_accademico}}", anno)

    for nome in SEZIONI:
        marcatore = re.compile(rf"^( *)<!-- {nome} -->$", re.MULTILINE)
        if nome in SEZIONI_NOTEBOOK:
            elenco = elenco_materiali(nome, materiali.get(nome, []), fonte_edizione, cartella_edizione / "notebooks")
        else:
            elenco = elenco_materiali(nome, link_utili.get(nome), fonte_link)
        pagina, numero = marcatore.subn(lambda m: indent(elenco, m[1]), pagina)
        if numero != 1:
            raise ValueError(f'dist/index.html - controlla il marcatore "{nome}"')
    return pagina


def genera_sito():
    corrente = (ROOT / "edizione.txt").read_text(encoding="utf-8-sig").strip()
    if not FORMATO_ANNO.fullmatch(corrente):
        raise ValueError("edizione.txt - usa il formato 2026-27")

    anni = {corrente}
    for fonte in (ROOT / "edizioni").glob("*/materiali.json"):
        anno = fonte.parent.name
        if not FORMATO_ANNO.fullmatch(anno):
            raise ValueError(f"edizioni/{anno}/ - usa il formato 2026-27")
        anni.add(anno)

    sorgente = ROOT / "dist"
    modello = (sorgente / "index.html").read_text(encoding="utf-8")
    ingresso = (sorgente / "ingresso.html").read_text(encoding="utf-8")
    link_utili = carica_materiali(ROOT / "link-utili.json")
    pagine = {anno: genera_edizione(anno, modello, link_utili) for anno in sorted(anni)}

    destinazione = ROOT / "_site"
    if destinazione.is_symlink() or destinazione.resolve() != destinazione:
        raise ValueError("_site deve essere una cartella del progetto")
    if destinazione.exists():
        rmtree(destinazione)
    copytree(
        sorgente, destinazione,
        ignore=ignore_patterns("index.html", "ingresso.html", "*.ipynb", ".ipynb_checkpoints"),
    )
    for anno, pagina in pagine.items():
        cartella = destinazione / anno
        cartella.mkdir()
        (cartella / "index.html").write_text(pagina, encoding="utf-8")
    (destinazione / "index.html").write_text(ingresso.replace("{{anno_accademico}}", corrente), encoding="utf-8")
    print(f"Sito pronto in _site/{corrente}/index.html")


if __name__ == "__main__":
    try:
        genera_sito()
    except (OSError, ValueError) as errore:
        raise SystemExit(errore) from errore
