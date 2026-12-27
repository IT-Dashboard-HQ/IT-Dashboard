"""Prüft die zweite Hürde vor einer Antwort ohne den Nutzer: parser_check.ps1 und die Schreibweise der Shell-Zeile. Ausgeführt wird kein geprüfter Befehl.
Braucht PowerShell (unter Windows powershell.exe 5.1, sonst pwsh oder der Pfad in PWSH). Aufruf: python3 tests/test_parser.py      dauert rund eine Minute"""
import contextlib, io, os, runpy, shutil, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
W = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(W / "it-dashboard")); sys.dont_write_bytecode = True
os.environ.setdefault("DOTNET_SYSTEM_GLOBALIZATION_INVARIANT", "1"); os.environ["DASHBOARD_HERMES"] = tempfile.mkdtemp()
import command_check as C, dashboard as D
if os.name != "nt": D.PARSER = os.environ.get("PWSH") or shutil.which("pwsh") or next((p for p in ("/tmp/pwsh/pwsh",) if Path(p).exists()), "")
n = [0, 0]
def p(was, gut, dazu=""): n[not gut] += 1; print("ok  " if gut else "FEHL", was, "" if gut else dazu)
# Die Shell-Zeile
for b in ("ls -la /c/Users", "df -h 2>/dev/null; ls 2>&1", "ps aux | sort -k3 -nr | head", """powershell -NoProfile -Command "Get-Service | Where-Object { \\$_.Status -eq 'Running' }\"""", "powershell -NoProfile -File C:/x/gut.ps1", "echo 'a b' && pwd", "ping -n 2 192.168.1.1"): p("einfach geschrieben: " + b, C.schlicht(b))
for b in ('ls "a"b', "ls 'a'\"b\"", "echo x\\ y", "ls $HOME", "sort *", "ls [a]", "sort {-o,x} y", "ls ~", "a & b", "ls > x", "ls < x", "echo `x`", 'echo "$x"', 'echo "a`b`"', "ls #x", "! ls", "(ls)", 'echo "a\\nb"', "test -v 'a[$(rm x)]'x"): p("nicht einfach: " + b, not C.schlicht(b))
if not D.PARSER or os.name == "nt" and not Path(D.PARSER).exists():
    print("PowerShell fehlt, der Parser wurde nicht geprüft"); print(f"{n[0]} gut, {n[1]} schlecht"); sys.exit(bool(n[1]))
G = D.Genehmigungen(None); urteil = lambda t: G._parser([t])
# Alles, was die eigene Prüfung in test_befehl.py als Lesen einstuft, muss auch der Parser so sehen
PS, echt = set(), C.powershell
def mit(t):
    r = echt(t)
    if r[0] == "liest": PS.add(t)
    return r
C.powershell = mit
with contextlib.redirect_stdout(io.StringIO()), contextlib.suppress(SystemExit): runpy.run_path(str(W / "tests/test_befehl.py"))
C.powershell = echt; PS = sorted(PS)
with ThreadPoolExecutor(4) as X:
    for t, u in zip(PS, X.map(urteil, PS)): p("harmlos: " + repr(t[:70]), u == "OK", u)
    NEIN = ["Remove-Item x", "(Get-Item x).Delete()", "$env:A = 'x'", "$env:PATH=='x'", "$function:ls = 'x'", "$global:x = 1", "(Get-Item x).IsReadOnly == $true", "(Get-Item x)[0]. IsReadOnly = $true", "gps x | foreach {} ('Kill')", "gps x | % Kill", "gps x | % -MemberName Kill", "Get-Date > x", "Get-Date 2>$nullx", "Get-Date | Tee-Object x",
            "[IO.File]::Delete('x')", "[Collections.Generic.List[string]]::new()", "'x' -as $t", "& ls", ". ./x", "& { ls }", "sc query x", "shutdown /s =1", "$t::Start('x')", "using module x\nGet-Date", "class A {}", "configuration A {}", "data { 1 }", "function Get-Date { rm x }", "function f { rm x }; f", "filter f { 1 }", "trap { 1 }; 1", "Get-Date; if (", "#requires -modules x\n1",
            "[Environment]::SetEnvironmentVariable('a','b')", "[Environment]::Exit(1)", "param([ValidateScript({rm x})]$a) 1", "$x = $(rm x)", "\"$(rm x)\"", "@{ a = rm x }", "switch (1) { 1 { rm x } }", "Get-Process | Sort-Object { $_.Kill() }", "Get-Process | Select-Object @{n='a';e={$_.Kill()}}", "$env:x++", "foreach ($env:x in 1) { }", "[ADSI]'x'", "[scriptblock]::Create('x')", "$m = 'Kill'; (gps x).$m()"]
    for t, u in zip(NEIN, X.map(urteil, NEIN)): p("abgelehnt: " + repr(t[:70]), u.startswith("NEIN"), u)
# Zusammenspiel: sicher nur, wenn beide zustimmen. Fällt der Parser aus, antwortet das Dashboard nie selbst
e = lambda b: G._einschaetzen("pc", {"befehl": b})
r = e('powershell -NoProfile -Command "Get-Date"'); p("beide einig: sicher", r["stufe"] == "liest" and r["sicher"], r)
C.powershell = lambda t: ("liest", []); r = e('powershell -NoProfile -Command "Remove-Item x"'); C.powershell = echt; p("irrt sich die eigene Prüfung, hält der Parser dagegen", r["stufe"] == "unklar" and not r["sicher"] and "Remove-Item" in r["funde"][0], r)
p("Shell-Zeile mit Tricks: nicht sicher", e("ls ~")["sicher"] is False); p("ohne PowerShell geht es ohne Parser", e("ls -la")["sicher"] is True)
alt, D.PARSER = D.PARSER, "/gibt/es/nicht"; r = e('powershell -NoProfile -Command "Get-Volume"'); p("Parser fehlt: nie von selbst", r["stufe"] == "liest" and not r["sicher"], r); D.PARSER = alt
G.bereit = True; G.stunde["pc"] = time.time() + 99; g = lambda b: G._warum_ohne_frage("pc", e(b)); p("Ab Werk aus: auch mit laufender Stunde keine Antwort", not G.stunde_an() and g("ls -la") is None and not G.vorab("pc"))
D.HIER = Path(os.environ["DASHBOARD_HERMES"]); G.stunde_setzen({"an": True}); p("eingeschaltet: Antwort nur auf Sicheres", g("ls -la") and g("ls ~") is None and g("rm x") is None); G.stunde_setzen({"an": False}); p("ausgeschaltet: laufende Stunden enden sofort", not G.stunde and not G.stunde_an())
print(f"{n[0]} gut, {n[1]} schlecht"); sys.exit(bool(n[1]))
