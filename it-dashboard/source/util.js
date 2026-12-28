export const $ = s => document.querySelector(s), warte = ms => new Promise(r => setTimeout(r, ms));
export const el = (art, o = {}, ...k) => { const e = document.createElement(art); for (const [n, v] of Object.entries(o)) if (v != null && v !== false) n === "k" ? e.className = v : n === "s" ? e.style.cssText = v : n === "html" ? e.innerHTML = v : n.startsWith("on") ? e.addEventListener(n.slice(2), v) : e.setAttribute(n, v === true ? "" : v); e.append(...k.flat(3).filter(x => x != null && x !== false)); return e; };
export const merke = { lies(n, s) { try { const w = localStorage.getItem("dashboard." + n); return w === null ? s : JSON.parse(w); } catch { return s; } }, setze(n, w) { try { localStorage.setItem("dashboard." + n, JSON.stringify(w)); } catch {} } };
const GELD = "$#"; // Schreibweise eines Betrags, # ist die Zahl
export const geld = (n, k = 2) => GELD.replace("#", n.toLocaleString("en-GB", { minimumFractionDigits: k, maximumFractionDigits: k })), zahl = n => Math.round(n).toLocaleString("en-GB"), gross = n => n >= 1e6 ? (n / 1e6).toLocaleString("en-GB", { maximumFractionDigits: 1 }) + " M" : n >= 1e4 ? zahl(n / 1000) + " K" : zahl(n);
/* Ein Antrag, den du jetzt entscheiden kannst. Mit Vorbehalt (etwas Neueres liegt vor, oder er ist nicht fertig) meldet er sich nicht */
/* In die Zwischenablage. Ohne Verschlüsselung gibt es den üblichen Weg im Browser nicht, dann über ein Textfeld */
export async function kopiere(text) {
  try { await navigator.clipboard.writeText(text); return true; } catch { }
  const f = document.createElement("textarea"); f.value = text; f.style.cssText = "position:fixed;opacity:0"; (document.querySelector("dialog[open]") || document.body).append(f); f.select(); let gut = false; try { gut = document.execCommand("copy"); } catch { } f.remove(); return gut;
}
export const reif = c => c.art === "wartet" && !(c.vorbehalt || []).length;
export const hm = z => new Date(z * 1000).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" }), hms = z => new Date(z * 1000).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
export const dauer = s => s < 1 ? "at once" : s < 60 ? Math.round(s) + " s" : s < 3600 ? Math.round(s / 60) + " min" : Math.floor(s / 3600) + " h " + Math.round(s % 3600 / 60) + " min";
export const zuId = k => k === "default" ? "leiter" : k, tagText = t => { const h = new Date(), d = new Date(t + "T12:00"), n = Math.round((new Date(h.getFullYear(), h.getMonth(), h.getDate(), 12) - d) / 864e5); return n === 0 ? "Today" : n === 1 ? "Yesterday" : d.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "numeric" }); };
export const ampel = (z, t) => el("span", { k: "ampel", "data-z": z }, t);
const drin = a => { if (a.status === 401) { location.href = "/anmelden"; throw new Error("not signed in"); } return a; }; // Sitzung zu Ende
export const holeJson = async p => { const a = drin(await fetch(p, { cache: "no-store" })); if (!a.ok) throw new Error("Data not readable"); return a.json(); };
export const sende = async (p, d) => { try { const a = await fetch(p, { method: "POST", headers: { "Content-Type": "application/json", "X-Dashboard": "1" }, body: JSON.stringify(d) }); return await drin(a).json(); } catch { return { fehler: "The dashboard is not answering. Start it again." }; } };
/* Gemeinsamer Stand: was Hermes gerade meldet. "reise" ersetzt die Gegenwart beim Nachspielen. */
export const S = { stand: null, ag: {}, alle: [], fehlt: 0, reise: null, seite: "buero" };
