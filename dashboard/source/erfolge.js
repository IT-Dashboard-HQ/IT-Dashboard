import { $, el, holeJson, merke, sende } from "./util.js"; import { Geraeusche } from "./geraeusch.js"; import { AUSBAU } from "./firma.js"; import { himmel } from "./himmel.js"; import { ANDENKEN } from "./garten.js";
/* Die 30 Erfolge: Liste, Meldung bei einem neuen Stern und der Weg in den Sternenhimmel. Was erreicht ist, rechnet der Server (achievements.py). */
export const E = { d: null }; let o = null; const AB = AUSBAU.find(a => a[1] === "Observatory")[0];
export const erreicht = () => E.d ? E.d.erfolge.filter(e => e.seit).length : 0, offen = () => o && o.fertig() >= AB, andenkenDa = () => E.d ? E.d.erfolge.filter(e => e.seit).map(e => e.id) : [];
const tag = z => new Date(z * 1000).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
export const stern = an => el("i", { k: "stern", "data-an": an ? "1" : null, "aria-hidden": "true" });
export function erfolgeBauen(opt) { o = opt; document.body.append(el("button", { id: "neuerstern", type: "button", hidden: true, onclick: () => { $("#neuerstern").hidden = true; zeigen(); } }));
  let zuletzt = ""; addEventListener("pointerdown", () => { const h = new Date().toDateString() + new Date().getHours(); if (h !== zuletzt) { zuletzt = h; gefunden("besuch"); } }, { passive: true }); }
/* Holt den Stand und meldet, was seit dem letzten Mal dazugekommen ist */
export async function erfolgeHolen() {
  try { E.d = await holeJson("/api/erfolge"); } catch { return; } const da = E.d.erfolge.filter(e => e.seit), alt = merke.lies("erfolge.gesehen", null), neu = Array.isArray(alt) ? da.filter(e => !alt.includes(e.id)) : da; o.neu(); if (!neu.length) return; merke.setze("erfolge.gesehen", da.map(e => e.id));
  E.frisch = [...(E.frisch || []), ...neu.map(e => e.id)]; melden(neu, !Array.isArray(alt));
}
let uhr; function melden(neu, erstes) { const b = $("#neuerstern"), viele = neu.length > 1 || erstes; b.replaceChildren(stern(true), el("span", {}, el("b", {}, viele ? `${neu.length} ${neu.length === 1 ? "Achievement" : "Achievements"}${erstes ? " are already yours" : " at once"}` : `New achievement: ${neu[0].name}`), viele ? `${neu.slice(0, 3).map(e => e.name).join(", ")}${neu.length > 3 ? " and more" : ""}` : neu[0].spruch, neu.some(e => ANDENKEN[e.id]) ? el("span", { k: "garten" }, `New in the garden: ${neu.filter(e => ANDENKEN[e.id]).slice(0, 3).map(e => ANDENKEN[e.id][0]).join(", ")}`) : null)); b.hidden = false; b.classList.remove("rein"); void b.offsetWidth; b.classList.add("rein"); Geraeusche.spiele("stern"); clearTimeout(uhr); uhr = setTimeout(() => { b.hidden = true; }, 9000); }
/* Etwas beim Herumklicken gefunden. Bekanntes wird nicht noch einmal gemeldet */
const gesagt = new Set(); export async function gefunden(id) { if (id !== "besuch" && (gesagt.has(id) || E.d && E.d.erfolge.some(e => e.id === id && e.seit))) return; gesagt.add(id); const a = await sende("/api/erfolg", { id }); if (a.fehler) { gesagt.delete(id); return; } if (a.neu && a.neu.length) erfolgeHolen(); }
/* Jede Seite einmal gesehen */
export function gesehen(seite, alle) { const L = [...new Set([...merke.lies("erfolge.seiten", []), seite])].filter(s => alle.includes(s)); merke.setze("erfolge.seiten", L); if (L.length === alle.length) gefunden("rundgang"); }
export const zeigen = () => offen() ? hinauf() : liste();
export function hinauf() { if (E.d) himmel({ ...o.himmel(), d: E.d, frisch: (E.frisch || []).splice(0), liste, klang: () => Geraeusche.spiele("stern") }); }
export function liste() {
  if ($("#erfolge") || !E.d) return; const n = erreicht(), alle = E.d.erfolge, fehlt = AB - o.fertig(), zu = () => D.close();
  const D = el("dialog", { id: "erfolge", k: "fenster", "aria-labelledby": "erfolge-titel", onclose: () => D.remove(), onclick: e => { if (e.target === D) zu(); } }, el("div", {}, el("button", { type: "button", k: "still zu", onclick: zu }, "Close"), el("h2", { id: "erfolge-titel" }, `${n} of ${alle.length} achievements`),
    el("p", { k: "hin" }, "Many come by themselves when you do good work. You'll find others by clicking around."),
    offen() ? el("button", { type: "button", k: "ja", onclick: () => { zu(); hinauf(); } }, "See in the observatory") : el("p", { k: "hin" }, `The observatory turns them into constellations. It will be ready once ${fehlt === 1 ? "one more project" : `${fehlt} more projects`} ${fehlt === 1 ? "is" : "are"} signed off.`),
    el("div", { k: "bilder" }, E.d.bilder.map(b => { const L = alle.filter(e => e.bild === b.id); return el("section", {}, el("h3", {}, b.name, el("small", {}, `${L.filter(e => e.seit).length} of ${L.length}`)), el("p", { k: "hin" }, b.text), el("ul", {}, L.map(e => el("li", { "data-an": e.seit ? "1" : null }, stern(e.seit), el("div", {}, el("b", {}, e.name), el("span", {}, e.text), e.seit ? el("em", {}, e.spruch) : null, ANDENKEN[e.id] ? el("span", { k: "garten" }, e.seit ? `In the garden: ${ANDENKEN[e.id][0]}. ${ANDENKEN[e.id][1]}` : `Brings to the garden: ${ANDENKEN[e.id][0]}`) : null, e.ziel ? el("span", { k: "weit" }, el("i", { s: `--w:${Math.round(e.stand / e.ziel * 100)}%` }), `${e.stand} of ${e.ziel}`) : null, e.seit ? el("time", {}, tag(e.seit)) : null))))); }))));
  document.body.append(D); D.showModal();
}
