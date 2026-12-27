"""Was macht ein Befehl, für den Hermes um Erlaubnis fragt? Liest Befehl und Skript selbst, statt dem Agenten zu glauben.

Vier Stufen: "liest" (nur bekannte Lesebefehle), "ablage" (dazu Ergebnisdateien im eigenen Arbeitsordner des Agenten),
"aendert" (etwas Bekanntes, das verändert oder löscht), "unklar" (alles andere). Im Zweifel immer "unklar":
Das Dashboard beantwortet damit Fragen selbst, wenn der Nutzer es vorher angekreuzt hat: eine Stunde lang nur "liest",
"ablage" höchstens als genau derselbe Befehl. Gelesen wird nur, was hier ausdrücklich steht. Alles andere kommt zu ihm.
"""
import hashlib
import re
from pathlib import Path, PureWindowsPath

GROESSTE = 200_000
SKRIPT = re.compile(r"\.(?:ps1|psm1|sh|bash|py|cmd|bat|js|mjs|vbs)$", re.I)

# Als ein Text je Liste, damit die Übersetzung (language.py) keine Befehlsnamen antastet
# Shell: erstes Wort eines Teilbefehls
LESEN = set(("echo printf ls date df du cat head tail wc grep sort uniq cut tr pwd cd true false whoami hostname uname uptime free ps stat file test [ basename dirname realpath which "
            "where sha256sum md5sum ping nslookup tracert traceroute netstat tasklist systeminfo ver type dir sleep seq exit diff cmp cygpath driverquery getmac arp ss lsblk lscpu "
            "lsusb jq").split())
# Lesebefehle, die mit bestimmten Angaben doch schreiben, stellen oder etwas starten: erlaubt sind nur diese Angaben
ANGABEN = [re.compile(m) for m in (
    r"date(?: (?:\+\S*(?: %\S*)*|-u|-R|-I\w*|--utc|--iso-8601\S*|--rfc-3339=\w+|/[tT]|-[dr] \S+|--date=\S+))*", r"hostname(?: -[fisdAI])?", r"arp(?: (?:-[aenv]+|[\d.]+))*", r"ss(?: -[a-zA-CE-JL-Z0-9]+)*",  # ss: ohne -K (beendet Verbindungen) und -D (schreibt eine Datei)
    r"sort(?: (?:-[bdfghiMnRrVsuzcCm]+|-k ?[\d.,bdfghinrRMV]+|-t ?\S|[^\s/-]\S*|/[^\s/]/\S+))*", r"uniq(?: -[cdDuiz]+| -[fsw] ?\d+)*(?: [^\s-]\S*)?", r"file(?: (?:-[bikLhNpsz0]+|--mime\S*|--brief))*(?: [^\s-]\S*)*")]
BEDINGT = set("date hostname arp ss sort uniq file".split())
# Dateien und Angaben, die nach Zugangsdaten aussehen: Auch Lesen kommt dann immer zu dir
HEIKEL = re.compile(r"\.env\b|auth\.json|login\.(?:old\.)?json|approval-code|schl(?:ue|ü)ssel|approval-token|allowed\.json|id_(?:rsa|ed25519|ecdsa)|\.(?:pem|pfx|p12|key|kdbx|ppk)\b|\.ssh\b|credential|passwor|passwd|kennwort|secret|geheim|token|cookies|login data|vault|api[-_ ]?key|key\s*=\s*clear|"
                    r"\bstate\.db|\bsam\b|securestring|clipboard", re.I)
# Eine Zuweisung an diese Namen kann bestimmen, welches Programm überhaupt läuft
UMGEBUNG = re.compile(r"\w*PATH\w*|LD_\w*|DYLD_\w*|BASH\w*|ENV|IFS|PS\w*|SHELL\w*|PROMPT\w*|COMSPEC|HOME|\w*OPT(?:ION)?S?|\w*PAGER|\w*EDITOR|GIT\w*|PYTHON\w*|NODE\w*|LESS\w*|TMP|TEMP|TMPDIR", re.I)
SYSTEM = re.compile(r"/(?:usr/)?s?bin|(?:[a-z]:|/[a-z])/windows/(?:system32|syswow64)(?:/(?:wbem|windowspowershell/v1\.0|openssh))?", re.I)
AENDERN = set(("rm rmdir del erase rd mv move ren rename dd mkfs format diskpart shutdown reboot kill pkill killall taskkill chmod chown icacls takeown setx passwd useradd userdel net sc "
              "schtasks apt apt-get winget choco pip npm msiexec docker systemctl service crontab truncate").split())
# Programme, die je nach Angabe lesen oder ändern: nur diese Formen lesen
NUR_SO = [re.compile(m, re.I) for m in (
    r"wmic(?:\.exe)?\s+[a-z]\w*(?:\s+where\s+(?:\"[^\"/]*\"|'[^'/]*'|\w+=\w+))?\s+(?:get|list)\b(?!.*\b(?:call|delete|create|set)\b)[^|;&/<>`$()]*$",  # ohne /node, /output und /format
    r"powercfg(?:\.exe)?\s+/(?:getactivescheme|list|l|query|q|a|availablesleepstates)\b[^|;&]*$", r"robocopy(?:\.exe)?\s(?=.*\s/L\b)(?!.*/(?:log|unilog|save|job|mov|purge|mir))[^|;&$]*$", r"reg(?:\.exe)?\s+query\s[^|;&]*$",
    r"sc(?:\.exe)?\s+(?:query|queryex|qc)\b[^|;&]*$", r"netsh(?:\.exe)?\s+(?!.*\b(?:add|set|delete|exec|reset|dump|import|export|start|stop|clear)\b)(?:\w+\s+){1,3}show\b[^|;&$]*$", r"net(?:\.exe)?\s+(?:start|view|share|user|statistics(?:\s+\w+)?)\s*$", r"schtasks(?:\.exe)?\s+/query\b(?!.*/(?:create|delete|change|run|end)\b)[^|;&]*$",
    r"ipconfig(?:\.exe)?(?:\s+/(?:all|displaydns))?\s*$", r"route(?:\.exe)?\s+print\b[^|;&]*$", r"winget(?:\.exe)?\s+(?:list|--version)\b[^|;&]*$", r"docker\s+(?:ps|images|version|info|stats\s+--no-stream)\b[^|;&]*$",
    r"systemctl\s+(?:status|is-active|is-enabled|list-units|list-timers)\b[^|;&]*$", r"fsutil(?:\.exe)?\s+volume\s+diskfree\s[^|;&]*$", r"wevtutil(?:\.exe)?\s+(?:qe|el|gl)\s[^|;&]*$")]

# PowerShell: nur diese Befehle lesen. Ein Wort wie Get oder Format am Anfang genügt nicht (Format-Volume löscht ein Laufwerk)
CMDLETS = set((
    "out-string out-null out-default out-host write-output write-host write-verbose write-warning write-error write-progress write-information new-timespan start-sleep set-strictmode "
    "select-object select-string select-xml where-object sort-object foreach-object group-object measure-object measure-command compare-object tee-object format-table format-list format-wide "
    "format-custom format-hex convertto-json convertto-csv convertto-html convertto-xml convertfrom-json convertfrom-csv convertfrom-stringdata join-path split-path resolve-path convert-path test-path "
    "test-connection test-netconnection resolve-dnsname get-date get-host get-culture get-uiculture get-timezone get-random get-unique get-member get-command get-help get-alias get-variable get-module "
    "get-psdrive get-psprovider get-process get-service get-content get-childitem get-item get-itemproperty get-itempropertyvalue get-location get-acl get-filehash get-authenticodesignature get-history "
    "get-computerinfo get-hotfix get-eventlog get-winevent get-counter get-ciminstance get-cimclass get-cimassociatedinstance get-wmiobject get-volume get-partition get-disk get-physicaldisk "
    "get-storagereliabilitycounter get-storagepool get-virtualdisk get-smbshare get-smbconnection get-smbmapping get-smbsession get-netipaddress get-netipconfiguration get-netipinterface get-netadapter "
    "get-netadapterstatistics get-netroute get-netneighbor get-nettcpconnection get-netudpendpoint get-netconnectionprofile get-netfirewallrule get-netfirewallprofile get-netfirewallportfilter "
    "get-netfirewalladdressfilter get-netfirewallapplicationfilter get-dnsclient get-dnsclientserveraddress get-dnsclientcache get-scheduledtask get-scheduledtaskinfo get-mpcomputerstatus get-mppreference "
    "get-mpthreat get-mpthreatdetection get-pnpdevice get-pnpdeviceproperty get-printer get-printjob get-package get-appxpackage get-windowsoptionalfeature get-windowsdriver get-localuser get-localgroup "
    "get-localgroupmember get-executionpolicy get-psreadlineoption get-tpm get-computerrestorepoint get-startapps get-processmitigation get-uptime get-error get-bitlockervolume").split())
METHODEN = set(("tostring trim trimend trimstart split substring tolower toupper tolowerinvariant toupperinvariant contains containskey startswith endswith indexof lastindexof padleft "
               "padright add adddays addhours addminutes addseconds subtract where getenumerator gettype toarray equals compareto touniversaltime tolocaltime tounixtimeseconds "
               "insert count getvalue").split())
TYPEN = set(("math system.math datetime system.datetime datetimeoffset timespan string system.string int long double decimal bool char convert guid regex version "
            "system.globalization.cultureinfo cultureinfo pscustomobject ordered").split())
WORTE = set(("if else elseif foreach for while do switch return break continue try catch finally param function exit in begin process end default throw until trap").split())
ALIASSE = set(("select where sort ft fl measure group gci gc gps gsv gcim gp gi dir ls cat echo foreach pwd sls").split())
AENDERNDE_VERBEN = set(("remove set stop start restart new clear disable enable uninstall install rename move copy add register unregister suspend resume reset update invoke import export save "
                       "send mount dismount initialize grant revoke block unblock limit repair optimize expand compress publish push pop undo checkpoint restore").split())

# Woran man erkennt, worum es geht. Alltagssprache, in dieser Reihenfolge.
WORUM = [(r"Win32_LogicalDisk|Get-Volume|Get-PSDrive|Get-Disk\b|Get-PhysicalDisk|\bdf\b", "how full the drives are"), (r"Win32_CDROMDrive", "which drives there are"),
         (r"PerfFormattedData|PerfRawData|Get-Counter|Win32_Processor", "how busy the computer is"), (r"Get-Process|Win32_Process\b|tasklist", "which programs are running"),
         (r"StartupCommand|CurrentVersion\\Run|Get-ScheduledTask|schtasks", "what starts by itself"), (r"Get-Service|Win32_Service|\bsc query", "which services are running"),
         (r"Win32_OperatingSystem|systeminfo|Get-ComputerInfo|\$PSVersionTable", "the Windows version and since when it has been running"), (r"PhysicalMemory|TotalVisibleMemory|FreePhysicalMemory", "how much memory is in use"),
         (r"Get-WinEvent|Get-EventLog|wevtutil", "messages in the Windows log"), (r"Get-HotFix|Microsoft\.Update", "installed updates"), (r"Get-NetIPAddress|Get-NetAdapter|ipconfig|Get-NetRoute|route print", "the network settings"),
         (r"Get-NetTCPConnection|netstat", "open connections"), (r"Test-NetConnection|Test-Connection|\bping\b|nslookup", "whether devices can be reached"), (r"Get-NetFirewall|netsh advfirewall", "the firewall settings"),
         (r"Get-MpComputerStatus|Get-MpPreference", "the state of virus protection"), (r"Get-ChildItem|robocopy|\bdu\b|\bls\b|\bdir\b", "files and folders and their size"), (r"Get-FileHash|sha256sum", "checksums, to compare before and after"),
         (r"Get-Content|\bcat\b", "the content of files"), (r"powercfg", "the power plan"), (r"docker (?:ps|images|info|stats)", "the containers")]


def entkernen(text):
    """PowerShell ohne Kommentare, Texte in Anführungszeichen durch Platzhalter ersetzt. In "…" eingesetzte $(…) bleiben stehen."""
    text = re.sub("[\u2018\u2019\u201a\u201b]", "'", re.sub("[\u201c\u201d\u201e]", '"', text))  # PowerShell nimmt auch typografische Anführungszeichen
    text = re.sub("[\u2013\u2014\u2015]", "-", text)  # und Gedankenstriche als Minus: „–as“ ist „-as“
    aus, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if text.startswith("<#", i):
            if i and text[i - 1] not in " \t\n;({|":
                return None  # mitten im Wort ist „<#“ kein Kommentar: „a<# …“ läuft danach weiter
            i = text.find("#>", i) + 2 if text.find("#>", i) >= 0 else n
        elif c == "#" and (i == 0 or text[i - 1] in " \t\n;({|"):
            i = text.find("\n", i) if text.find("\n", i) >= 0 else n
        elif c == "#":
            return None  # Kommentar oder Teil eines Wortes? Das entscheidet, was danach läuft
        elif text.startswith(("@'", '@"'), i):
            ende = text.find("\n" + text[i + 1] + "@", i)
            if ende < 0:
                return None
            if text[i + 1] == '"' and "$(" in text[i:ende]:
                return None
            aus.append(" 0 ")
            i = ende + 3
        elif c == "'":
            j = i + 1
            while j < n and not (text[j] == "'" and text[j + 1:j + 2] != "'"):
                j += 2 if text[j] == "'" else 1
            if j >= n:
                return None
            aus.append(" 0 ")
            i = j + 1
        elif c == '"':
            j = i + 1
            while j < n and text[j] != '"':
                if text[j] == "`":
                    j += 2
                    continue
                if text.startswith("$(", j):
                    tiefe, k = 1, j + 2
                    while k < n and tiefe:
                        tiefe += {"(": 1, ")": -1}.get(text[k], 0)
                        k += 1
                    innen = entkernen(text[j + 2:k - 1])
                    if innen is None:
                        return None
                    aus.append("\n" + innen + "\n")
                    j = k
                    continue
                j += 1
            if j >= n:
                return None
            aus.append(" 0 ")
            i = j + 1
        else:
            aus.append(c)
            i += 1
    return "".join(aus)


def powershell(text):
    """(Stufe, Funde) für PowerShell. Ablage: Dateien schreiben, wohin entscheidet pruefen()."""
    roh = entkernen(re.sub(r"\r\n?", "\n", text))
    if roh is None:
        return "unklar", ["The script could not be read completely."]
    if "`" in roh:
        roh = re.sub(r"`\n", " ", roh)
        if "`" in roh:
            return "unklar", ["Contains characters that hide what is run."]
    aendert, unklar, schreibt = [], [], []
    for wort in re.findall(r"(?<![\w$.\-/\\])([A-Za-z]+-[A-Za-z][A-Za-z0-9]*)", roh):
        w = wort.lower()
        verb = w.split("-")[0]
        if w in ("out-file", "set-content", "add-content", "export-csv", "export-clixml", "tee-object", "start-transcript", "stop-transcript"):
            schreibt.append(wort)
        elif w == "new-object":
            unklar.append(wort)
        elif w in CMDLETS:
            continue
        elif verb in AENDERNDE_VERBEN:
            aendert.append(wort)
        else:
            unklar.append(wort)
    # Umwandlungen wie [ADSI] öffnen Wege, die kein Befehl verrät. Auch hintereinander („[string][IO.StreamWriter]'x'“) und mit Leerzeichen („[ IO.StreamWriter ]“)
    for typ in re.findall(r"(?<![\w$])\[\s*([A-Za-z][\w.]*)\s*(?:\[\s*\]\s*)?\]", roh):
        if typ.lower() not in TYPEN | {"object", "hashtable", "array", "switch", "void", "byte", "int64", "uint64", "int32", "uint32", "single", "float", "parameter", "cmdletbinding", "environment", "system.environment", "psobject"}:
            unklar.append(f"[{typ}]")
    if re.search(r"(?<![\w$])\[\s*[A-Za-z][\w.]*\s*\[(?!\s*\])", roh):
        unklar.append("[…[…]]")  # zusammengesetzte Typen
    if re.search(r"(?<![\w-])-as\b(?!\s*(?:\[|(?:table|list)\b))", roh, re.I):
        unklar.append("calls something by name")  # „'x' -as $typ“: Der Typ steht nicht da
    for davor, wort, rest in re.findall(r"(^|[|;\n{(=])\s*(%|foreach(?:-object)?)(?![\w-])\s*(-(?:process|begin|end)\s*\{|[^\n]?)", roh, re.I):
        if rest[-1:] != "{" and not (wort.lower() == "foreach" and rest == "(" and davor != "|"):
            unklar.append("calls something by name")  # „| ForEach-Object Kill“
    if re.search(r"[)\]}\w?]\s*(?:\.|::)\s*(?:\$|0\s|\(|\{)", re.sub(r"\d+(?:\.\d+)+", "0", roh)) or re.search(r"\.\s*foreach\s*\((?!\s*\{)", roh, re.I):
        unklar.append("calls something by name")  # „.$m()“, „.ForEach('Kill')“
    if re.search(r"(?:resolve-dnsname|test-(?:net)?connection|nslookup|ping)\b[^\n;|]*\"[^\"\n]*\$[^\"\n]*\.[a-z]{2,}\.?\"", text, re.I):
        unklar.append("sends something along in a network name")
    if re.search(r"""(?:^|["'\s=(,]|::|\bfile:)(?:\\\\|//)[\w.?]""", re.sub(r"https?://", "", text), re.I):  # auch FileSystem::\\pc\x, file://pc/x und \\?\UNC\pc\x
        unklar.append("accesses another computer")
    for typ, name in re.findall(r"\[\s*([\w.\[\],]+)\s*\]\s*::\s*(\w+)", roh):
        if typ.lower() not in TYPEN and not (typ.lower() in ("environment", "system.environment") and (name.lower().startswith("get") or name.lower() in ("machinename", "username", "osversion", "processorcount", "newline", "is64bitoperatingsystem", "tickcount"))):
            unklar.append(f"[{typ}]::{name}")
    # „::“ gibt es nur hinter einem ausgeschriebenen Typ. „$t::Start()“ ruft auf, was in $t steht. Pfade wie Registry::HKLM zählen nicht
    if len(re.findall(r"::", roh)) != len(re.findall(r"(?<![\w$)\]}])\[\s*[\w.\[\],]+\s*\]\s*::|(?<![\w$.\\)\]}])(?:Registry|FileSystem|Certificate)::", roh, re.I)):
        unklar.append("calls something by name")
    for name in re.findall(r"\.\s*([A-Za-z_]\w*)\s*\(", roh):  # auch hinter „?.“
        if name.lower() not in METHODEN | {"foreach"}:
            (aendert if re.match(r"delete|kill|stop|remove|terminate|create|put|change|set|start|write|invoke|copy|move|shutdown|reboot", name, re.I) else unklar).append(f".{name}()")
    if re.search(r"(?<!&)&(?!&)", re.sub(r"[1-6*]?>&[12]", " ", roh)) or re.search(r"(?:^|[\n;|({}=]|&&|\|\|)\s*\.\s*[$({0\s]", roh):
        unklar.append("starts another program")
    # auch „$env:A, $b = …“, „($env:A) = …“ und „$env:A -= …“
    if re.search(r"\$env:\w+[\s)]*(?:,[^=\n;|{}()]*)?(?:[-+*/%?]{0,2}=(?!=)|\+\+|--)|\$(?:global|script):?\w*:\w+\s*=", roh, re.I):
        unklar.append("changes environment variables")
    if re.search(r"\$(?!(?:env|global|script|local|private|using):)[A-Za-z_]\w*:[\w?*]", roh, re.I):
        unklar.append("changes commands through a drive")  # „$function:whoami = …“, „$alias:ls = …“
    if re.search(r"\)\s*\.\s*\w+\s*=[^=]|\$\w+(?:\.\w+)+\s*=[^=]", roh):
        unklar.append("sets a property")
    um = re.sub(r"[1-6*]?>&1|[1-6*]?>{1,2}\s*\$null", " ", roh)
    if ">" in um:
        schreibt.append(">")
    # Umleitungen stehen frei nach einem Abstand. Alles andere ist eine Rechnung, die in eine Datei schreibt („;7>x“, „$a*1>x“), oder nicht zu lesen
    if len(re.findall(r">+", um)) != len(re.findall(UMLEITUNG, um)):
        unklar.append("Contains characters that hide what is run.")
    # Jede Anweisung muss mit etwas Bekanntem beginnen. Was hier nicht vorkommt, ist unklar
    stuecke, lage = re.split(r"(&&|\|\||[\n;|{}()])", roh), []
    for k in range(0, len(stuecke), 2):
        davor, vorher = stuecke[k - 1] if k else "", stuecke[k - 2] if k else ""
        if davor == "{":  # in @{ … } steht vor „=“ ein Schlüssel, überall sonst etwas, dem man zuweisen kann
            lage.append("tabelle" if vorher.rstrip().endswith("@") else "block")
        elif davor == "(":  # ebenso in [Parameter(Mandatory=$true)]
            lage.append("tabelle" if re.fullmatch(r"\s*(?:[\[\]$,].*)?\[\s*[\w.]+\s*", vorher, re.S) else "klammer")
        elif davor in (")", "}") and lage:
            lage.pop()
        nach_klammer, s, vorn = davor in (")", "}"), stuecke[k].strip(), davor != ")"
        if (gleich := re.split(r"(?<![<>=!])=(?!=)", s))[1:]:
            # „shutdown /s =1“ ist keine Zuweisung: Steht links kein Ziel, wird ab dort alles als Befehl gelesen
            ab = next((i for i, links in enumerate(gleich[:-1]) if not zuweisbar(links, i == 0 and lage[-1:] == ["tabelle"])), len(gleich) - 1)
            if any("." in re.sub(r"\[[^\[\]]*\]|\d+\.\d+", "", links) for i, links in enumerate(gleich[:ab]) if i or lage[-1:] != ["tabelle"]):
                unklar.append("sets a property")  # auch „$a[0].IsReadOnly = …“ und „(…)[0].LastWriteTime = …“
            if ab:
                s, nach_klammer, vorn = "=".join(gleich[ab:]).strip(), False, True
        elif m := re.match(r"\$[\w:]+\s+in\s+(.*)$", s, re.I | re.S):
            s, vorn = m[1].strip(), True
        while m := re.match(r"(?:return|throw|exit|else|elseif|if|do|try|finally|begin|process|end|while|until|switch|for|foreach|catch|trap|default|param|break|continue|in)(?![\w-])\s*", s, re.I):
            s, vorn = s[m.end():], True
        if not s or re.match(r"function\s+[\w-]+\s*$", s, re.I):
            continue
        if vorn and (m := re.match(r"(?:%|foreach-object)(?![\w-])\s*(.*)$", s, re.I | re.S)):
            # an jeder Stelle, an der ein Befehl stehen kann: „return ForEach-Object -InputObject $p -MemberName Kill“
            if stuecke[k + 1:k + 2] != ["{"] or not re.fullmatch(r"(?:-(?:process|begin|end))?", m[1].strip(), re.I):
                unklar.append("calls something by name")
            continue
        # Hinter einer Klammer geht ein Ausdruck weiter: „(…).Name“, „(…) / 2“. Mit Abstand ist der Punkt ein Aufruf: „if (1) {}. C:\\x.ps1“
        if re.match(r"[$@\[\-+*,:!?%<>]", s) or re.match(r"\d+(?:\.\d+)?(?:[kmgt]b)?(?![\w.\\/:])", s, re.I) or nach_klammer and (re.match(r"\.\w", stuecke[k]) or re.match(r"[/\]]", s)):
            continue
        m = re.match(r"([A-Za-z][\w.]*)(?=\s|$|,)", s)
        if re.match(r"[A-Za-z]+-[A-Za-z][A-Za-z0-9]*(?![\w.\\/:-])", s):
            continue  # oben geprüft
        if not m:
            unklar.append(s.split()[0][:40])
            continue
        w = m[1].lower().removesuffix(".exe")
        # „sc“ ohne .exe ist in Windows PowerShell Set-Content: „sc query x“ schreibt eine Datei
        if w in ALIASSE and not m[1].lower().endswith(".exe") or m[1].lower() != "sc" and any(p.match(s) for p in NUR_SO) or w in LESEN - {"type", "where"} and nur_lesend(s.split()):
            continue
        (aendert if w in AENDERN | {"iex", "ri", "kill", "sp", "spps", "copy", "cp", "ni", "curl", "wget", "iwr", "irm", "saps"} else unklar).append(m[1])
    if HEIKEL.search(text):
        unklar.append("touches something that looks like credentials")
    if aendert:
        return "aendert", eindeutig(aendert)
    if unklar:
        return "unklar", eindeutig(unklar)
    return ("ablage", eindeutig(schreibt)) if schreibt else ("liest", [])


def zuweisbar(links, schluessel=False):
    """Steht links vom „=“ ein Ziel wie $a, $a.b, [int]$a oder $a, $b? Als Schlüssel einer Tabelle genügt ein einzelnes Wort."""
    links = re.sub(r"\s*([\[\],])\s*", r"\1", re.sub(r"[-+*/%?]{1,2}$", "", links.strip()).strip())
    return not re.search(r"\s", links) and (schluessel or links[:1] in ("", "$", ".", "[", "]", ","))


def nur_lesend(worte):
    """Ein Programm aus LESEN mit seinen Angaben. Bei einigen entscheidet erst die Angabe, ob es nur liest."""
    name = PureWindowsPath(worte[0]).name.lower().removesuffix(".exe")
    # bash rechnet den Namen hinter -v aus: test -v 'a[$(…)]' und printf -v 'a[$(…)]' führen aus, was in der Klammer steht
    if name in ("test", "[") and any(w in ("-v", "-R") for w in worte[1:]) or name == "printf" and worte[1:2] and worte[1].startswith("-v"):
        return False
    if name in ("ping", "nslookup", "tracert", "traceroute") and any("$" in w for w in worte[1:]):
        return False  # der Name, nach dem gefragt wird, trägt sonst etwas nach draußen
    if name not in BEDINGT:
        return True
    zeile = " ".join([name, *worte[1:]])
    return "$" not in zeile and any(m.fullmatch(zeile) for m in ANGABEN)


RANG = ["liest", "ablage", "unklar", "aendert"]
UMLEITUNG = r"(?:^|(?<=[\s;|(){}]))[1-6*]?>{1,2}(?!>)"


def eindeutig(liste):
    return list(dict.fromkeys(liste))[:8]


def zerlegen(befehl):
    """Teilbefehle einer Shell-Zeile, Anführungszeichen beachtet. None: nicht sicher zerlegbar."""
    teile, jetzt, i, zitat, geschuetzt = [], "", 0, "", -1
    if "\r" in befehl:
        return None
    while i < len(befehl):
        c = befehl[i]
        if zitat != "'" and (c == "`" or befehl.startswith("$(", i) or re.match(r"\$\{(?!\w+\})", befehl[i:]) or not zitat and befehl.startswith(("<<", "<(", ">(", "$'", '$"'), i)):
            return None  # verschachtelt
        if zitat:
            jetzt += c
            if c == "\\" and zitat == '"':
                jetzt += befehl[i + 1:i + 2]
                i += 1
            elif c == zitat:
                zitat = ""
        elif c in "'\"":
            zitat = c
            jetzt += c
        elif c == "\\":
            jetzt += befehl[i:i + 2]
            i += 1
            geschuetzt = len(jetzt)
        elif c == "#" and (not jetzt or jetzt[-1] in " \t" and geschuetzt != len(jetzt)):  # nach „\ “ beginnt kein Kommentar
            i = befehl.find("\n", i) if befehl.find("\n", i) >= 0 else len(befehl)
            continue
        elif c in ";\n" or befehl.startswith(("&&", "||"), i) or c == "|":
            teile.append(jetzt.strip())
            jetzt = ""
            i += 1 if befehl.startswith(("&&", "||"), i) else 0
        elif c == "&" and not re.search(r">$", jetzt):
            return None  # im Hintergrund
        else:
            jetzt += c
        i += 1
    return None if zitat else [t for t in [*teile, jetzt.strip()] if t]


def ohne_zitat(t):
    if len(t) > 1 and t[0] == t[-1] == '"':
        return re.sub(r'\\([\\"$`])', r"\1", t[1:-1])
    return t[1:-1] if len(t) > 1 and t[0] == t[-1] == "'" else t


def entzitiert(text):
    """Ein Text so, wie ihn die Shell weitergibt: Anführungszeichen und Rückstriche aufgelöst, auch mitten im Wort ("Remove-"'Item')."""
    aus, i, zitat = "", 0, ""
    while i < len(text):
        c = text[i]
        if zitat == "'":
            zitat, aus = ("", aus) if c == "'" else (zitat, aus + c)
        elif c == "\\" and i + 1 < len(text) and (not zitat or text[i + 1] in '\\"$`\n'):
            aus += text[i + 1].replace("\n", "")
            i += 1
        elif c in "'\"" and not zitat:
            zitat = c
        elif c == zitat:
            zitat = ""
        else:
            aus += c
        i += 1
    return aus


WORT = re.compile(r"""(?:[^\s"']+|"(?:\\.|[^"\\])*"|'[^']*')+""")


def schlicht(befehl):
    """Ist die Shell-Zeile so einfach geschrieben, dass die Shell nichts daran ändert? Nur dann darf eine Antwort ohne den Nutzer kommen.
    Texte in Anführungszeichen stehen für sich, sonst gibt es nur Buchstaben, Ziffern und wenige Zeichen ohne eigene Bedeutung."""
    t = re.sub(r"(?<=\s)(?:2>&1|2>\s?/dev/null)(?=\s|[;|]|$)", "", befehl.strip())
    t = re.sub(r"""(?:(?<=\s)|^)(?:'[^']*'|"(?:[^"\\$`!]|\\[\\"$])*")(?=\s|[;|]|$)""", "x", t)
    return bool(re.fullmatch(r"[\w\s./:=,;|%+@-]*(?:&&[\w\s./:=,;|%+@-]*)*", t))


def fuer_den_parser(texte):
    """Was parser_check.ps1 wissen muss: die Texte und was als Lesen gilt. Dieselben Listen wie hier, damit es nur eine Wahrheit gibt."""
    programme = "wmic powercfg robocopy reg sc.exe netsh net schtasks ipconfig route winget docker systemctl fsutil wevtutil".split()
    return {"texte": texte, "befehle": sorted(CMDLETS - {"tee-object"} | ALIASSE | LESEN | {"%", "?", "foreach-object"} | set(programme) - {"sc.exe"} | {"sc"}), "methoden": sorted(METHODEN | {"foreach"}),
            "typen": sorted(TYPEN | set("object hashtable array switch void byte int64 uint64 int32 uint32 single float environment system.environment psobject".split()))}


def pruefen(befehl, ablage=None, sammeln=None):
    """Alles, was das Freigabefenster braucht. ablage: Arbeitsordner des Agenten (…/cache), nur dort gilt Schreiben als harmlos.
    sammeln: Liste, in die jeder geprüfte PowerShell-Text kommt, für die zweite Prüfung mit dem echten Parser."""
    befehl = str(befehl or "")
    stufen, funde, skripte, werte, eigene, ort = [], [], [], {}, {}, [""]
    teile = zerlegen(befehl)

    def melden(stufe, *was):
        stufen.append(stufe)
        funde.extend(was)

    def einsetzen(t):
        return re.sub(r"\$\{?(\w+)\}?", lambda m: werte.get(m[1], m[0]), t)

    def im_arbeitsordner():
        """Hat der Befehl vorher in den eigenen Ordner gewechselt? Sonst läuft vielleicht eine andere Datei gleichen Namens."""
        z = einsetzen(ort[0]).replace("\\", "/").lower()
        z = re.sub(r"^/([a-z])/", r"\1:/", z)
        return bool(re.fullmatch(r"\$\{?(?:tmpdir|tmp|temp)\}?", ort[0], re.I)) or bool(ablage) and ".." not in z and (z + "/").startswith(str(ablage).replace("\\", "/").lower().rstrip("/") + "/")

    def finden(name):
        pfad = einsetzen(ohne_zitat(name))
        m = re.match(r"^/([a-zA-Z])/(.*)", pfad)  # Schreibweise der Git-Shell
        pfad = Path(f"{m[1]}:/{m[2]}" if m else pfad)
        if pfad.is_absolute():
            return (pfad, True) if pfad.is_file() else (None, False)
        treffer = [p for p in Path(ablage).rglob(PureWindowsPath(str(pfad)).name)] if ablage and Path(ablage).is_dir() else []
        return (treffer[0], im_arbeitsordner()) if len(treffer) == 1 else (None, False)

    def skript(name):
        kurz = PureWindowsPath(ohne_zitat(name)).name
        if kurz in eigene:
            text, pfad, sicher, texte = eigene[kurz], None, ohne_zitat(name) == kurz, []
        else:
            pfad, sicher = finden(name)
            try:
                if not pfad or pfad.stat().st_size > GROESSTE:
                    raise OSError
                roh = pfad.read_bytes()
                text = roh.decode("utf-16" if roh[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig", "replace")
                # Ohne Kennung am Anfang liest Windows PowerShell die Datei anders als alle übrigen. Geprüft werden dann beide Lesarten
                texte = [] if roh[:2] in (b"\xff\xfe", b"\xfe\xff") or roh[:3] == b"\xef\xbb\xbf" or roh.isascii() else [roh.decode("cp1252", "replace")]
            except OSError:
                skripte.append({"name": kurz, "text": None, "pfad": None, "summe": None})
                return melden("unklar", f"The content of {kurz} could not be read.")
        skripte.append({"name": kurz, "text": text, "pfad": str(pfad) if pfad else None, "summe": hashlib.sha256(text.encode("utf-8")).hexdigest()})
        if not sicher:
            melden("unklar", f"It is not certain which {kurz} is run.")
        if kurz.lower().endswith((".ps1", ".psm1")):
            if sammeln is not None:
                sammeln.extend((text, *texte))
            s, f = max([powershell(x) for x in (text, *texte)], key=lambda e: RANG.index(e[0]))
            if s == "ablage" and not in_ablage(text):
                s, f = "aendert", [f"writes files: {', '.join(f)}"]
            return melden(s, *f)
        return melden("unklar", f"{kurz} is not a PowerShell script. The dashboard cannot judge it.")

    def in_ablage(text):
        """Schreibt das Skript nur in seinen eigenen Ordner? Jedes Ziel muss sich darauf zurückführen lassen."""
        if not ablage:
            return False
        basis = str(ablage).replace("\\", "/").lower().rstrip("/")
        gut = {m[1].lower() for m in re.finditer(r"\$(\w+)\s*=\s*(?:\$PSScriptRoot|Split-Path\b[^\n;]*\$(?:PSCommandPath|MyInvocation)[^\n;]*|\$env:(?:TEMP|TMP|TMPDIR)\b)", text, re.I)}
        gut |= {m[1].lower() for m in re.finditer(r"\$(\w+)\s*=\s*['\"]([^'\"$]+)['\"]", text) if m[2].replace("\\", "/").lower().startswith(basis + "/") and ".." not in m[2]}
        for _ in range(4):  # $aus = Join-Path $ordner 'x.txt' oder "$ordner\\x.txt"
            gut |= {m[1].lower() for m in re.finditer(r"\$(\w+)\s*=\s*(?:Join-Path\s+(?:-Path\s+)?\$(\w+)\s+['\"][^'\"$]*['\"]|\"\$(\w+)[\\/][^\"$]*\")", text, re.I) if (m[2] or m[3]).lower() in gut and ".." not in m[0]}
        # Wird eine dieser Variablen noch einmal anders gesetzt, zählt sie nicht mehr
        gut = {g for g in gut if len(re.findall(rf"\$(?:\w+:)?{g}\s*[+\-*/]?=", text, re.I)) == 1}
        ziele = [m[1] or m[2] for m in re.finditer(r"(?:Out-File|Set-Content|Add-Content|Export-Csv|Export-Clixml|Tee-Object|Start-Transcript)\b(?:\s+-(?!FilePath|LiteralPath|Path)\w+(?::?\s*\$?\w+)?)*\s*(?:-(?:FilePath|LiteralPath|Path)\s+)?(\"[^\"]*\"|'[^']*'|\([^)]*\)|\$?[^\s;|]+)|" + UMLEITUNG + r"\s*(\"[^\"]*\"|'[^']*'|\$?[^\s;|&]+)", text, re.I)]
        if not ziele:
            return False
        for z in ziele:
            if z.lower() in ("$null", "&1"):
                continue
            m = re.match(r"[\"']?\$(?:\{)?(\w+)(?:\})?(?:[\"']?$|[\\/][^\"$]*\"?$)", z) or re.match(r"\(\s*Join-Path\s+\$(\w+)\s+['\"][^'\"$]*['\"]\s*\)$", z, re.I)
            if (not m or m[1].lower() not in gut | {"psscriptroot"}) and not z.strip("\"'").replace("\\", "/").lower().startswith(basis + "/") or ".." in z:
                return False
        return True

    if teile is None:
        melden("unklar", "The command is nested. The dashboard cannot judge it.")
        teile = []
        for name in dict.fromkeys(re.findall(r"[\w$:{}/\\.\-]+\.(?:ps1|sh|py|cmd|bat)\b", befehl)):
            skript(name)
    for t in teile:
        t = re.sub(r"\s*(?:2>&1|[12]?>\s*(?:/dev/null|NUL))(?=\s|$)", "", t).strip()
        while m := re.match(r"(\w+)=(\"(?:\\.|[^\"\\])*\"|'[^']*'|[^\s\"']*)(?:\s+|$)", t):
            if UMGEBUNG.fullmatch(m[1]):
                melden("unklar", f"sets {m[1]}")
            werte[m[1]] = einsetzen(ohne_zitat(m[2]))
            t = t[m.end():]
        if not t:
            continue
        O = list(WORT.finditer(t))
        if O[0][0] == "timeout" and len(O) > 2:
            O = O[2:]
        W = [o[0] for o in O]
        erstes = PureWindowsPath(ohne_zitat(W[0])).name.lower().removesuffix(".exe")
        ordner = re.sub(r"[\\/][^\\/]*$", "", ohne_zitat(W[0])).replace("\\", "/") if re.search(r"[\\/]", W[0]) else ""
        blank = re.sub(r"\\.|\"(?:\\.|[^\"\\])*\"|'[^']*'", " 0 ", t)
        umleitung = re.search(r"(?<!\d)>\s*(\"[^\"]*\"|'[^']*'|[^\s>]+)\s*$", t) if blank.count(">") == 1 else None
        if re.search(r"[\\/]", W[0]) and not SYSTEM.fullmatch(ordner) and not SKRIPT.search(erstes):
            melden("unklar", ohne_zitat(W[0])[:60])
            continue
        if ">" in blank and not (umleitung and erstes in ("printf", "echo") and SKRIPT.search(ohne_zitat(umleitung[1]))):
            melden("aendert", "writes a file")
            continue
        if erstes == "cd":
            ort[0] = ohne_zitat(W[1]) if len(W) == 2 else "?"
        if erstes in ("powershell", "pwsh"):
            k, art = 1, ""
            while k < len(W) and not art:  # Angaben der Reihe nach, sonst versteckt sich vor -File noch ein -Command
                w = W[k].lower()
                if w in ("-noprofile", "-nop", "-nologo", "-noninteractive", "-noni", "-mta", "-sta"):
                    k += 1
                elif w in ("-executionpolicy", "-ep", "-ex", "-exec", "-windowstyle", "-w", "-outputformat", "-inputformat"):
                    k += 2
                else:
                    art = {"-file": "datei", "-f": "datei", "-command": "befehl", "-c": "befehl"}.get(w, "?")
            if art == "datei" and k + 1 < len(W):
                skript(W[k + 1])
            elif art == "befehl" and " ".join(W[k + 1:]).strip("\"' ") not in ("", "-"):
                # Ein $ ohne \ davor ersetzt schon die Shell. Was dann bei PowerShell ankommt, steht hier nicht
                # Dasselbe gilt für * ? [ { ohne Anführungszeichen: Dort setzt die Shell Dateinamen ein, und ein Name wie „;Remove-Item x;“ wird zum Befehl
                if any(re.search(r"(?<!\\)(?:\\\\)*\$", re.sub(r"'[^']*'", "", w) if not w.startswith('"') else w) for w in W[k + 1:]) or re.search(r"[*?\[{]", re.sub(r"\\.|\"(?:\\.|[^\"\\])*\"|'[^']*'", "", t[O[k + 1].start():])):
                    melden("unklar", "The shell inserts something into the command.")
                an_ps = entzitiert(t[O[k + 1].start():])  # genau der Text, der bei PowerShell ankommt
                if sammeln is not None:
                    sammeln.append(an_ps)
                s, f = powershell(an_ps)
                melden("aendert" if s == "ablage" else s, *(["writes files"] if s == "ablage" else f))
            elif art == "?" and w.startswith("-e"):
                melden("unklar", "The command is encoded.")
            else:
                melden("unklar", "PowerShell without a visible command.")
        elif umleitung:  # schreibt ein Skript und startet es gleich danach: nur im eigenen Ordner und nur, wenn der Inhalt ganz dasteht
            ziel, inhalt = ohne_zitat(umleitung[1]), WORT.findall(t[:umleitung.start()])[1:]
            fest = len(inhalt) == 1 and re.fullmatch(r"'[^']*'", inhalt[0]) and not re.search(r"%|\\(?!n)" if erstes == "printf" else r"\\", inhalt[0])
            if fest and im_arbeitsordner() and re.fullmatch(r"[\w.-]+", ziel):
                eigene[ziel] = inhalt[0][1:-1].replace("\\n", "\n") if erstes == "printf" else inhalt[0][1:-1]
                melden("ablage", ">")
            else:
                melden("aendert", f"writes the file {PureWindowsPath(ziel).name}")
        elif erstes in ("rm", "del") and im_arbeitsordner() and all(ohne_zitat(w) == "-f" or ohne_zitat(w) in eigene for w in W[1:]):
            continue  # räumt nur das eigene Hilfsskript wieder weg
        elif SKRIPT.search(erstes) or erstes in ("bash", "sh", "python", "python3", "node", "cmd", "py"):
            ziel = next((w for w in W if SKRIPT.search(ohne_zitat(w))), None)
            skript(ziel) if ziel else melden("unklar", erstes)
        elif erstes in BEDINGT | {"test", "[", "printf"} and re.search(r"[*?{]|\[\S", blank):
            melden("unklar", erstes)  # die Shell setzt Dateinamen ein, und ein Name wie „--output=x“ oder „-v“ wird zur Angabe
        elif "$" not in t and any(p.match(" ".join([erstes, *W[1:]])) for p in NUR_SO) or erstes in LESEN and nur_lesend([re.sub(r"[\"'\\]", "", w) for w in W]):
            melden("liest")
        else:
            melden("aendert" if erstes in AENDERN or "-" in erstes and erstes.split("-")[0] in AENDERNDE_VERBEN else "unklar", erstes)
    if HEIKEL.search(befehl):
        melden("unklar", "touches something that looks like credentials")
    stufe = max(stufen, key=RANG.index) if stufen else "unklar"
    alles = befehl + "\n" + "\n".join(s["text"] or "" for s in skripte)
    return {"stufe": stufe, "funde": eindeutig(funde), "skripte": skripte, "worum": [t for m, t in WORUM if re.search(m, alles, re.I)][:4], **angaben(alles),
            "abdruck": abdruck(befehl, skripte)}


def angaben(text):
    """Was der Agent selbst dazu schreibt: Zeilen „# What:“ und „# Why:“ am Anfang des Skripts."""
    f = lambda *n: next((m[1].strip()[:240] for x in n if (m := re.search(rf"^\s*#\s*(?:{x})\s*:\s*(.+)$", text, re.M | re.I))), "")
    return {"was": f("What|Was"), "warum": f("Why|Warum")}


def abdruck(befehl, skripte):
    return hashlib.sha256("\0".join([" ".join(befehl.split()), *(f"{s['name']}:{s['summe']}" for s in skripte)]).encode("utf-8")).hexdigest()
