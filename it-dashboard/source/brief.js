import { el, S, warte, hm, merke, sende, tagText } from "./util.js";
/* Briefkasten: Aufträge, die ein Assistent außerhalb von Hermes vorbereitet. Wer eine Datei abgelegt hat, lässt sich nicht prüfen, deshalb behauptet die Seite es auch nicht. Du liest den ganzen Text, erst dein Klick schickt ihn los.
   Er geht immer mit Unterschrift raus. Daran erkennt der IT-Leiter: Das ist ein Auftrag und nie eine Freigabe. */
export const UNTERSCHRIFT = "(Prepared job, sent by me. Not an approval.)", briefe = () => S.reise || !S.stand ? [] : S.stand.briefe || [];
const wann = z => { const t = tagText(new Date(z * 1000).toLocaleDateString("sv")); return `${t === "Today" ? "today" : t === "Yesterday" ? "yesterday" : t} at ${hm(z)}`; };
/* "Später" gilt für die Briefe, die gerade da sind. Kommt ein neuer, meldet sich der Balken wieder. */
export const neue = () => { const weg = merke.lies("brief.spaeter", []); return briefe().filter(b => !weg.includes(b.id)); }, spaeter = () => merke.setze("brief.spaeter", briefe().map(b => b.id));
export const briefZeile = (b, f) => el("button", { type: "button", k: "chg post", onclick: () => f(b.id) }, el("b", { k: "nr" }, el("span", { k: "zeichen", html: '<svg viewBox="0 0 18 14" width="18" height="14" shape-rendering="crispEdges" aria-hidden="true"><path d="M0 1h18v12H0zM2 3v1h1v1h2v1h2v1h4V6h2V5h2V4h1V3z" fill-rule="evenodd"/></svg>' })), el("span", {}, b.titel, el("small", {}, b.herkunft ? `Job, according to the text from: ${b.herkunft}` : "Job, not sent yet")));
/* **so** wird fett und `so` Schreibmaschinenschrift. Sonst bleibt der Text Zeichen für Zeichen, wie er rausgeht */
export const gesetzt = t => t.split(/(\*\*[^*\n]+\*\*|`[^`\n]+`)/).map(x => /^\*\*[^*]+\*\*$/.test(x) ? el("b", {}, x.slice(2, -2)) : /^`[^`]+`$/.test(x) ? el("code", {}, x.slice(1, -1)) : x.replace(/\*\*/g, ""));
let d = null;
export function brief(id, melde) {
  if (d || document.querySelector("dialog[open]")) return; const B = briefe(), b = B.find(x => x.id === id) || B[0]; if (!b) { melde("No job is waiting right now. Jobs that another assistant prepares for the Head of IT arrive here."); return; }
  const frei = performance.now() + 900, meld = el("p", { k: "meld", role: "status" }, b.sperre), zeige = el("p", { k: "wort" }, gesetzt(b.text)), feld = el("textarea", { hidden: true, maxlength: 7500, "aria-label": "Edit job" }), zu = () => d && d.close();
  const tun = async (weg, daten) => { [ja, nein, aendern].forEach(k => { k.disabled = true; }); meld.textContent = ""; const { fehler } = await sende(weg, daten); if (fehler) { meld.textContent = fehler; nein.disabled = false; aendern.disabled = !!b.sperre; ja.disabled = !!b.sperre; return false; } if (S.stand) S.stand.briefe = briefe().filter(x => x.id !== b.id); return true; };
  const ja = el("button", { type: "button", k: "ja", disabled: true, onclick: async () => { if (!await tun("/api/brief-senden", feld.hidden ? { id: b.id } : { id: b.id, text: feld.value })) return; zu(); melde("Goes to the Head of IT in 6 seconds. Until then you can take it back in the chat."); } }, "Send");
  const nein = el("button", { type: "button", k: "nein", onclick: async () => { if (await tun("/api/brief-weg", { id: b.id })) { zu(); melde("Discarded. The letter is still in the folder “verworfen”."); } } }, "Discard");
  const aendern = el("button", { type: "button", k: "nein", disabled: !!b.sperre, onclick: () => { feld.value = b.text; feld.style.height = Math.min(innerHeight * .5, Math.max(180, zeige.offsetHeight + 30)) + "px"; feld.hidden = false; zeige.hidden = true; aendern.remove(); feld.focus(); } }, "Edit");
  d = el("dialog", { k: "fenster mappe brief", "aria-labelledby": "br-t", onclose: () => { d.remove(); d = null; }, onclick: e => { if (e.target === d && feld.hidden) zu(); } }, el("div", {},
    el("header", {}, el("b", { k: "nr" }, "Job"), el("div", {}, el("h2", { id: "br-t" }, b.titel), el("p", { k: "hin" }, b.herkunft ? [el("b", { k: "herkunft" }, `According to the text from: ${b.herkunft}`), ` Left ${wann(b.zeit)}. This has not been verified.`] : `Draft for the Head of IT, left ${wann(b.zeit)}. Origin not stated and not verified.`)), el("button", { type: "button", k: "still zu", onclick: zu }, "Close")),
    el("div", { k: "blatt" }, el("div", { k: "bogen" }, zeige, feld, el("p", { k: "unter" }, UNTERSCHRIFT)), el("p", { k: "hin" }, "Other assistants leave jobs here. The dashboard cannot verify who really wrote one, so read the whole text. The signature is always added and tells the Head of IT: a job, not an approval.")),
    el("div", { k: "knoepfe" }, meld, nein, aendern, ja)));
  document.body.append(d); d.showModal(); d.querySelector(".blatt").scrollTop = 0; if (!b.sperre) warte(Math.max(0, frei - performance.now())).then(() => { ja.disabled = false; });
}
