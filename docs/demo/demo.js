/* The live demo on the website: the real dashboard, with recorded answers instead of a server.
   Nothing is sent anywhere and nothing is stored: fetch answers from scenes.<language>.json, localStorage only lives in memory. */
(() => {
  const DE = document.documentElement.lang === "de", T = DE ? {
    aus: "In der Demo ist das ausgeschaltet.", team: "In der Demo antwortet nur der IT-Leiter.", liest: "antwortet dir",
    frei: "**Kurz:** Das hier ist die Demo, dahinter steckt keine KI. Deshalb kann ich darauf nicht richtig antworten.\n\nIn deinem eigenen Dashboard würde ich mir das jetzt ansehen und die Arbeit verteilen.\n\n**Dein Teil:** Ganz oben steht, wie die Geschichte weitergeht.",
    f18: "**Kurz:** Kurz weg ist nur das WLAN, etwa eine Minute lang. Alles am Kabel läuft weiter.\n\nGeht etwas schief, lädt Noah die gesicherten Router-Einstellungen zurück. Das dauert zwei Minuten.\n\n**Dein Teil:** Bitte entscheide über Antrag 018.",
    f19: "**Kurz:** Du kannst jedes der drei Programme weiter selbst starten. Gelöscht wird nichts.\n\nDie Sicherung startet wie bisher von allein.\n\n**Dein Teil:** Bitte entscheide über Antrag 019.",
    f3: "**Kurz:** Security und Compliance prüfen gerade die neue Fassung. Ich melde mich, sobald beide fertig sind.\n\nFür dich nichts zu tun."
  } : {
    aus: "This is switched off in the demo.", team: "In the demo only the head of IT answers.", liest: "is answering you",
    frei: "**In short:** This is the demo, there is no AI behind it. So I can't really answer that.\n\nIn your own dashboard I would look into it now and hand out the work.\n\n**Your part:** The bar at the top tells you how the story goes on.",
    f18: "**In short:** Only the Wi-Fi is gone, for about a minute. Everything on a cable keeps running.\n\nIf something goes wrong, Noah loads the saved router settings. That takes two minutes.\n\n**Your part:** Please decide on request 018.",
    f19: "**In short:** You can still start each of the three programs yourself. Nothing is deleted.\n\nThe backup keeps starting by itself, as before.\n\n**Your part:** Please decide on request 019.",
    f3: "**In short:** Security and Compliance are reviewing the new version right now. I'll report back as soon as both are done.\n\nNothing for you to do."
  };
  /* No 3D graphics in this browser: say so and show a picture instead of loading forever */
  const flaeche = document.createElement("canvas"), kann = (() => { try { return !!flaeche.getContext("webgl2"); } catch { return false; } })();
  if (!kann) {
    const start = document.getElementById("start"), kasten = document.createElement("div"), bild = document.createElement("img"), satz = document.createElement("p");
    kasten.style.cssText = "position:fixed;inset:0;z-index:99;background:#0b1024;color:#eef2ff;overflow:auto;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;padding:18px;box-sizing:border-box;font:500 18px/1.5 Saira,sans-serif;text-align:center";
    satz.style.cssText = "margin:0;max-width:640px"; satz.textContent = DE ? "Dein Browser zeigt gerade keine 3D-Grafik, deshalb läuft die Demo hier nicht. Schalte in den Einstellungen die Grafikbeschleunigung ein oder nimm einen anderen Browser. So sieht es aus:" : "Your browser is not showing 3D graphics right now, so the demo can't run here. Turn on graphics acceleration in the settings or try another browser. This is what it looks like:";
    bild.src = DE ? "../images/de/company.jpg" : "../images/company.jpg"; bild.alt = ""; bild.style.cssText = "max-width:min(960px,100%);max-height:65vh;height:auto";
    kasten.append(satz, bild); if (start) start.hidden = true; document.body.append(kasten); return;
  }
  flaeche.getContext("webgl2")?.getExtension("WEBGL_lose_context")?.loseContext();
  /* The clock: every visit starts on 13 April 2027 at 10:24, in the visitor's own time zone */
  const ECHT = Date, BASIS = ECHT.UTC(2027, 3, 13, 10, 24) / 1000, ZONE = new ECHT(2027, 3, 13, 10, 24).getTime() / 1000 - BASIS;
  let vor = null; const uhr = () => (BASIS + ZONE) * 1000 + (vor === null ? 9000 : 9000 + performance.now() - vor);
  window.Date = class extends ECHT { constructor(...a) { a.length ? super(...a) : super(uhr()); } static now() { return uhr(); } };
  vor = performance.now();
  const heute = "2027-04-13", topf = { "dashboard.pixel": '"fein"', "dashboard.hinweis.gefragt": "true", "dashboard.antrag.spaeter": "[]", "dashboard.lage": JSON.stringify(heute), "dashboard.witze": "false" };
  const speicher = { getItem: k => k in topf ? topf[k] : null, setItem: (k, w) => { topf[k] = String(w); }, removeItem: k => { delete topf[k]; }, clear: () => { for (const k in topf) delete topf[k]; }, key: i => Object.keys(topf)[i] ?? null, get length() { return Object.keys(topf).length; } };
  for (const n of ["localStorage", "sessionStorage"]) Object.defineProperty(window, n, { value: speicher, configurable: true });

  /* Scenes: what was recorded, and when the visitor got there */
  const wahr = window.fetch.bind(window), daten = wahr(DE ? "scenes.de.json?v=44a744ddfe" : "scenes.en.json?v=1dca402558").then(a => a.json());
  let D = null, szene = "start", neben = "", nummer = 0, wechsel = 0; const wann = [], eigene = [], jetzt = () => uhr() / 1000;
  const marken = () => D.topf[S().marken], voll = n => n === "start" ? n : n + neben, S = () => D.szenen[szene], melden = () => { try { parent.postMessage({ demo: szene }, location.origin); } catch { } };
  /* Recorded times move to the moment at which this visitor saw the scene */
  const zeit = t => { const M = marken(); if (t < 1799e6 || t > 1812e6) return t; for (let i = 1; i < M.length; i++) if (t > M[i - 1] - 3 && (t <= M[i] - 3 || i === M.length - 1)) { const d = t - M[i]; return (wann[i] ?? jetzt()) + (d > 0 ? d : d / 20); } return t + ZONE; };
  const um = v => typeof v === "number" ? zeit(v) : Array.isArray(v) ? v.map(um) : v && typeof v === "object" ? Object.fromEntries(Object.entries(v).map(([k, w]) => [k, um(w)])) : v;
  const teil = p => { const s = S()[p] || D.szenen.start[p]; return s === undefined ? null : um(typeof s === "number" ? D.topf[s] : Object.fromEntries(Object.entries(s._).map(([k, i]) => [k, D.topf[i]]))); };
  function weiter(n) { szene = voll(n); wann[marken().length - 1] = jetzt(); clearTimeout(wechsel); const auto = { s1: ["s2", 15e3], s3: ["s4", 14e3], s5: ["ende", 13e3] }[n]; const los = () => { if (Object.values(entschieden).some(e => e.art === "nein" && /^(wartet|unterwegs)$/.test(e.status))) wechsel = setTimeout(los, 1000); else weiter(auto[0]); };
    if (auto) wechsel = setTimeout(los, auto[1]); melden(); }

  /* What the visitor decided or wrote */
  let warten = [], lauf = null; const entschieden = {};
  const letzte = () => teil("chat?mit=leiter").nachrichten.filter(n => n.von === "default").at(-1).text;
  function senden(text, danach) {
    const n = { id: "d" + ++nummer, zeit: jetzt(), text, an: "default", ab: jetzt() + 4, intern: false, danach }; warten.push(n); return n.id;
  }
  setInterval(() => {
    if (!D || lauf && lauf.status === "laeuft" || !warten.length || warten[0].ab > jetzt()) return;
    const n = warten.shift(), e = Object.values(entschieden).find(e => e.nachricht === n.id), ab = performance.now(); if (e) e.status = "unterwegs";
    lauf = { id: n.id, zeit: jetzt(), an: "default", intern: false, frage: n.text, status: "laeuft", text: "", davor: [], schritte: [], fehler: "", ende: null };
    const { szene: ziel, text } = n.danach; const voraus = ziel ? (() => { const alt = szene; szene = voll(ziel); const t = letzte(); szene = alt; return t; })() : text;
    const tippen = setInterval(() => {
      const f = Math.min(1, Math.max(0, performance.now() - ab - 1500) / 2200); lauf.text = voraus.slice(0, Math.ceil(voraus.length * f)); if (f < 1) return;
      clearInterval(tippen); eigene.push({ id: n.id, zeit: lauf.zeit, von: "ich", an: "default", text: n.text, art: "" });
      if (e) e.status = "uebergeben"; if (ziel === "aus" && !szene.startsWith("s2")) eigene.push(...teil("chat?mit=leiter").nachrichten.filter(m => m.zeit > wann[2] + 1)); if (ziel) weiter(ziel); else eigene.push({ id: n.id + "a", zeit: jetzt(), von: "default", an: "ich", text, art: "" });
      Object.assign(lauf, { status: "fertig", ende: jetzt() });
    }, 120);
  }, 200);

  const kurz = t => { t = t.replace(/\*\*/g, "").replace(/\s+/g, " "); return t.length > 90 ? t.slice(0, 89) + "…" : t; };
  const akten = L => L.map(c => { const e = entschieden[c.id]; if (!e || !/wartet/.test(c.art)) return c; const anders = e.stand !== c.stand; return { ...c, art: e.art !== "frage" && !anders ? "entschieden" : c.art, du: { art: e.art, zeit: e.zeit, status: e.status, nachricht: e.nachricht, weg: null, geaendert: anders } }; });
  const mitEigenen = L => [...L, ...eigene].sort((a, b) => a.zeit - b.zeit);
  function holen(p, q) {
    if (p === "stand") { const s = teil("stand"), l = s.agenten.find(a => a.id === "default"); s.zeit = jetzt(); s.aenderungen = akten(s.aenderungen); l.nachrichten = (l.nachrichten || 0) + eigene.length; if (lauf && lauf.status === "laeuft") Object.assign(l, { zustand: "arbeitet", taetigkeit: T.liest, seit: lauf.zeit }); return s; }
    if (p === "chat/lauf") return { warten: warten.map(({ danach, ...n }) => n), lauf };
    if (p === "chat") { if (q.get("mit")) { const c = teil("chat?mit=" + q.get("mit")) || { mit: q.get("mit"), mehr: false, nachrichten: [] }; if (c.mit === "leiter") { c.nachrichten = mitEigenen(c.nachrichten); const l = c.nachrichten.filter(n => n.von === "default").at(-1); for (const n of c.nachrichten) if (n.von === "default" && n !== l) n.text = n.text.replace(/\n\n\*\*(Your part|Dein Teil):\*\*[^]*$/, ""); } return c; } const c = teil("chat"), f = c.faeden.find(f => f.id === "leiter"), n = mitEigenen([f.letzte]).at(-1); f.anzahl += eigene.length; f.letzte = { ...n, text: kurz(n.text) }; return c; }
    if (p === "protokoll") { const d = teil(p); d.aenderungen = akten(d.aenderungen); return d; }
    if (p === "ki") return teil("ki?tage=" + (["1", "7", "30"].includes(q.get("tage")) ? q.get("tage") : "30"));
    if (p === "vorhaben" && q.get("nr")) return teil("vorhaben?nr=" + q.get("nr")) || { nachrichten: [] };
    if (p === "ablauf" || p === "lage") { const d = teil(p); d.jetzt = jetzt(); return d; }
    if (p === "sender") return { sender: [] };
    if (p === "version") return { version: teil("stand").version };
    return teil(p) || { fehler: T.aus };
  }
  function schicken(p, d) {
    const text = String(d.text || "").trim();
    if (p === "entscheiden") {
      const P = S().probe && Object.fromEntries(Object.entries(S().probe._).map(([k, i]) => [k, D.topf[i]])), c = akten(teil("stand").aenderungen).find(c => c.id === d.id); if (!P || !c || c.art !== "wartet") return { fehler: T.aus };
      const wort = P[d.art + (text || d.art === "frage" ? "@@" : "")].replace("@@", () => text || "…"); if (d.probe) return { fehler: null, text: wort };
      const wo = szene.replace(/(-n)+$/, ""), danach = d.art === "nein" ? { szene: wo === "start" ? "s1" : "aus", neben: wo === "start" } : d.art === "ja" ? { szene: wo === "start" ? "s1" : "s5" } : wo === "s2" ? { szene: "s3" } : { text: wo === "start" ? T.f18 : wo === "s3" ? T.f3 : T.f19 };
      if (danach.neben) neben = "-n"; const id = senden(wort, danach); entschieden[d.id] = { art: d.art, zeit: jetzt(), status: "wartet", nachricht: id, stand: c.stand, neben: danach.neben }; return { fehler: null, id };
    }
    if (p === "chat") { if (d.an && d.an !== "default") return { fehler: T.team }; if (!text) return { fehler: T.aus }; return { fehler: null, id: senden(text, { text: T.frei }) }; }
    if (p === "chat-zurueck") { warten = warten.filter(n => n.id !== d.id); for (const k in entschieden) if (entschieden[k].nachricht === d.id) { if (entschieden[k].neben) neben = ""; delete entschieden[k]; } return { fehler: null }; }
    if (p === "hinweis-weg" || p === "erfolg") return { fehler: null };
    return { fehler: T.aus };
  }
  window.fetch = async (u, o) => {
    const [weg, frage] = String(u).split("?"); if (!weg.startsWith("/")) return wahr(u, o); if (!D) { D = await daten; wann[0] = marken()[0] + ZONE; melden(); }
    const p = weg.replace("/api/", ""), a = o && o.method === "POST" ? schicken(p, JSON.parse(o.body || "{}")) : holen(p, new URLSearchParams(frage || "")); return new Response(JSON.stringify(a), { status: 200, headers: { "Content-Type": "application/json" } });
  };
  /* The button in the yellow bar: close what is open, then open this request */
  window.demoOeffnen = async nr => {
    const c = D && window.demoMappe && teil("stand").aenderungen.find(c => c.id.endsWith(nr)); if (!c) return;
    for (const d of document.querySelectorAll("dialog[open]")) d.close();
    setTimeout(() => window.demoMappe(c.id), 60);
  };

  /* What the real one looks up once a minute should not lag behind the story here */
  const takt = window.setInterval; window.setInterval = (f, ms, ...a) => takt(f, ms >= 2e4 ? 3000 : ms, ...a);
  window.EventSource = class { close() { } addEventListener() { } };
  const auf = window.open; window.open = a => { try { if (new URL(a, location.href).host === "github.com") return auf.call(window, a, "_blank", "noopener"); } catch { } return null; };
})();
