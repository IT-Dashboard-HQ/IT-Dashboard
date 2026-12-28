"""Prüft die Unterschrift (signature.py) und das Unterschreiben (tools/sign.py). Aufruf: python3 tests/test_signature.py"""
import io, json, os, sys, tempfile, zipfile
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(REPO / "tools"), str(REPO / "it-dashboard")]; sys.dont_write_bytecode = True
T = Path(tempfile.mkdtemp()); os.environ["IT_DASHBOARD_KEY"] = str(T / "key" / "release-key.json")
import sign, signature as S
n = [0, 0]
def ok(was, gut, dazu=""): n[not gut] += 1; print("ok  " if gut else "FEHL", was, "" if gut else dazu)
# Beispiele aus RFC 8032, Abschnitt 7.1
for i, (s, p, m, u) in enumerate((("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60", "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a", "", "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"),
        ("4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb", "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c", "72", "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"),
        ("c5aa8df43f9f837bedb7442f31dcb7b166d38535076f094b85ce3a2e0b4458f7", "fc51cd8e6218a1a38da47ed00230f0580816ed13ba3303ac5deb911548908025", "af82", "6291d657deec24024827e69c3abe01a30ce548a284743a445e3680d7db5ac3ac18ff9b538d16f290ae67f760984dc6594a7c15e9716ed28dc027beceea1ec40a")), 1):
    s, p, m, u = map(bytes.fromhex, (s, p, m, u)); ok(f"RFC 8032, Beispiel {i}", sign.oeffentlich(s) == p and sign.unterschreiben(s, m) == u and S.stimmt(p, m, u))
ok("ein Bit anders: ungültig", not any(S.stimmt(p, m, bytes(b ^ (1 << k % 8) if j == k // 8 else b for j, b in enumerate(u))) for k in range(0, 512, 7)))
ok("anderer Text, anderer Schlüssel: ungültig", not S.stimmt(p, m + b" ", u) and not S.stimmt(sign.oeffentlich(b"y" * 32), m, u))
ok("zweite Schreibweise derselben Unterschrift: ungültig", not S.stimmt(p, m, u[:32] + (int.from_bytes(u[32:], "little") + S.L).to_bytes(32, "little")))
klein = (1).to_bytes(32, "little"); ok("entarteter Schlüssel: ungültig", not S.stimmt(klein, m, klein + bytes(32))); ok("Unsinn: ungültig, kein Absturz", not any(S.stimmt(a, m, b) for a, b in ((b"", b""), (b"\xff" * 32, u), (p, b"\xff" * 64), (p, u[:63]))))
# Schlüsseldatei
d = sign.verschliessen(s, "vier alte graue Esel"); ok("Schlüssel ist mit der Passphrase zu öffnen, mit einer anderen nicht", sign.oeffnen(d, "vier alte graue Esel") == s and sign.oeffnen(d, "vier alte graue esel") is None)
ok("im Klartext steht er nicht darin", s.hex() not in json.dumps(d)); d["locked"] = "00" * 32; ok("veränderte Datei: wird bemerkt", sign.oeffnen(d, "vier alte graue Esel") is None)
# Der ganze Weg, wie der Besitzer ihn geht
worte = iter(["kurz", "vier alte graue Esel", "vertippt vertippt", "vier alte graue Esel", "vier alte graue Esel", "falsch", "vier alte graue Esel"]); sign.getpass.getpass = lambda _: next(worte)
ok("Schlüssel anlegen", sign.main(["--new-key"]) == 0 and sign.ORT.exists()); vorher = sign.ORT.read_bytes(); ok("ein vorhandener wird nie überschrieben", sign.main(["--new-key"]) == 1 and sign.ORT.read_bytes() == vorher)
z = T / "it-dashboard-1.2.3.zip"
with zipfile.ZipFile(z, "w") as q: q.writestr(sign.INFO, json.dumps({"version": "1.2.3"})); q.writestr("a", "b" * 5000)
offen = (sign.ORT.with_name("public-key.txt").read_text().strip(),); ok("vorher nicht unterschrieben", sign.main(["--check", str(z)]) == 1); ok("unterschreiben, beim zweiten Versuch mit der richtigen Passphrase", sign.main([str(z)]) == 0 and sign.lesen(z, offen) == ("1.2.3", True))
with zipfile.ZipFile(z) as q: ok("die Datei bleibt heil", q.testzip() is None and q.read("a") == b"b" * 5000 and len(q.namelist()) == 2); k = q.comment
ok("ein Dashboard mit anderem Schlüssel nimmt sie nicht", not sign.lesen(z, (sign.oeffentlich(b"y" * 32).hex(),))[1]); ok("ohne hinterlegten Schlüssel auch nicht", not S.echt(b"x", k, ()))
print(f"{n[0]} gut, {n[1]} schlecht"); sys.exit(bool(n[1]))
