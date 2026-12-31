"""Zweite Sprache für das Programm. Der Code selbst ist auf Englisch.

Ist in settings.json „sprache“ auf „de“ gestellt, werden die festen Texte beim Laden der Module durch die aus
languages/de.json ersetzt. Was dort fehlt, bleibt auf Englisch. Nachrichten, Protokolle und Namen fasst das nicht an.
Für die Oberfläche macht source/bauen.mjs dasselbe und legt dashboard.de.js an.
"""
import ast
import importlib.abc
import importlib.machinery
import importlib.util
import json
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
SPRACHEN = ("en", "de")
MODULE = ("dashboard", "command_check", "auto_approved", "login", "report", "achievements", "remote_approval", "hints", "project_actions", "balance", "names", "qr", "encryption")
MARKE = "\x00"  # steht in f-Texten für einen eingesetzten Wert


def eingestellt(ordner=HIER):
    try:
        wahl = json.loads((ordner / "settings.json").read_text(encoding="utf-8")).get("sprache")
    except (OSError, ValueError, AttributeError):
        wahl = None
    return wahl if wahl in SPRACHEN else "en"


def tabelle(sprache, datei):
    d = json.loads((HIER / "languages" / f"{sprache}.json").read_text(encoding="utf-8"))
    return {k.replace("{}", MARKE): v.replace("{}", MARKE) for k, v in {**d["texte"], **d["dateien"].get(datei, {})}.items()}


def uebersetzen(text, t):
    if text in t:
        return t[text]
    if "<" not in text or not re.search(r"</?[a-z][a-z0-9]*[ >]", text):
        return text
    teile = re.split(r"(<style>.*?</style>|<[^<>]*>)", text, flags=re.S)  # HTML: nur was man liest
    for i, x in enumerate(teile):
        if i % 2 == 0:
            kern = x.strip()
            teile[i] = x.replace(kern, t[kern]) if kern in t else x
        else:
            teile[i] = re.sub(r'((?:alt|title|aria-label|placeholder)=")([^"]*)"', lambda m: m[1] + t.get(m[2], m[2]) + '"', x).replace('lang="en"', 'lang="de"')
    return "".join(teile)


class Tausch(ast.NodeTransformer):
    def __init__(self, t):
        self.t = t

    def visit_Constant(self, n):
        if isinstance(n.value, str):
            n.value = uebersetzen(n.value.replace("{}", MARKE), self.t).replace(MARKE, "{}")
        elif isinstance(n.value, bytes):
            try:
                n.value = uebersetzen(n.value.decode("utf-8"), self.t).encode("utf-8")
            except UnicodeDecodeError:
                pass
        return n

    def visit_JoinedStr(self, n):
        werte = [v for v in n.values if not isinstance(v, ast.Constant)]
        for v in werte:
            v.value = self.visit(v.value)  # die Formatangabe dahinter bleibt
        alt = "".join(v.value if isinstance(v, ast.Constant) else MARKE for v in n.values)
        neu = uebersetzen(alt, self.t)
        if neu != alt and neu.count(MARKE) == len(werte):
            n.values = []
            for i, stueck in enumerate(neu.split(MARKE)):
                if stueck:
                    n.values.append(ast.copy_location(ast.Constant(stueck), n))
                if i < len(werte):
                    n.values.append(werte[i])
        return n


class Lader(importlib.machinery.SourceFileLoader):
    sprache = "de"

    def get_code(self, name):  # nie aus __pycache__, dort liegt die englische Fassung
        return self.source_to_code(self.get_data(self.path), self.path)

    def source_to_code(self, daten, pfad, **_):
        baum = Tausch(tabelle(self.sprache, Path(pfad).name)).visit(ast.parse(daten, pfad))
        return compile(ast.fix_missing_locations(baum), pfad, "exec", dont_inherit=True)


class Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        pfad = HIER / f"{name}.py"
        if name not in MODULE or not pfad.exists():
            return None
        return importlib.util.spec_from_file_location(name, pfad, loader=Lader(name, str(pfad)))


def einschalten(sprache=None):
    """Vor dem Laden der anderen Module aufrufen. Gibt die Sprache zurück, die gilt."""
    sprache = sprache or eingestellt()
    if sprache != "en" and not any(isinstance(f, Finder) for f in sys.meta_path):
        for name in MODULE:
            sys.modules.pop(name, None)
        sys.meta_path.insert(0, Finder())
    return sprache
