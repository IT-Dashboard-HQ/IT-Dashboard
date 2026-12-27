import { $, el, holeJson, merke, sende } from "./util.js";
/* Freitagsrunde und Wochenbericht. Die Zahlen rechnet das Dashboard, hier werden sie nur erzählt. */
export async function wocheHolen(w) { try { return await holeJson("/api/woche" + (w ? "?woche=" + w : "")); } catch { return null; } }
export const bericht = (w, pdf) => `/wochenbericht${pdf ? ".pdf" : ""}${w ? "?woche=" + w : ""}`;
/* Freitag ab 16 Uhr bis Sonntag, einmal je Woche */
export function faellig(d) { const t = d.getDay(); if (!(t === 5 && d.getHours() >= 16 || t === 6 || t === 0)) return null; const k = new Date(d); k.setDate(d.getDate() - (t + 6) % 7); const s = k.toLocaleDateString("sv"); return merke.lies("freitagsrunde", "") === s ? null : s; }
/* Zu welcher Woche gehört die letzte Freitagsrunde? Ab Freitag 16 Uhr die laufende, davor die vorige. */
export function rundenwoche(d) { const m = new Date(d.getFullYear(), d.getMonth(), d.getDate() - (d.getDay() + 6) % 7, 12), t = d.getDay(); if (!(t === 5 && d.getHours() >= 16 || t === 6 || t === 0)) m.setDate(m.getDate() - 7); const so = new Date(m); so.setDate(m.getDate() + 6); m.setDate(m.getDate() + 3); return { name: `${m.getFullYear()}-W${String(1 + Math.floor(Math.round((m - new Date(m.getFullYear(), 0, 1, 12)) / 864e5) / 7)).padStart(2, "0")}`, sonntag: so.toLocaleDateString("sv") }; }
/* Holt das PDF mit der Seite selbst und legt es als fertige Datei ab. Der Umweg über den PDF-Betrachter scheitert in manchen Browsern: Er lädt die Adresse beim Speichern ein zweites Mal. */
export const alsPdf = (w, text) => el("a", { href: bericht(w, true), k: "still", onclick: async ev => {
  ev.preventDefault(); const a = ev.currentTarget; if (a.dataset.holt) return; a.dataset.holt = "1"; a.textContent = "Creating PDF …"; let sagt = "That did not work. Reload the page and try again.";
  try { const r = await fetch(bericht(w, true)), typ = r.headers.get("Content-Type") || ""; if (r.ok && typ.startsWith("application/pdf")) { const u = URL.createObjectURL(await r.blob()), l = document.createElement("a"); l.href = u; l.download = ((r.headers.get("Content-Disposition") || "").match(/filename="([^"]+)"/) || [])[1] || "Weekly report.pdf"; document.body.append(l); l.click(); l.remove(); setTimeout(() => URL.revokeObjectURL(u), 6e4); sagt = ""; } else if (typ.startsWith("text/plain")) sagt = await r.text(); } catch (f) { console.error(f); }
  a.textContent = sagt || text; delete a.dataset.holt; if (sagt) setTimeout(() => { a.textContent = text; }, 6000); } }, text);
export const knoepfe = d => el("p", { k: "berichtk" }, el("a", { href: bericht(d.woche), target: "_blank", k: "ja" }, "View weekly report"), alsPdf(d.woche, "Save as PDF"));
/* Ein Bild vom Büro für den Bericht: eines am Tag, dazu eines, wenn die Glocke läutet */
export async function foto(zeichnen, nr) {
  try { const q = zeichnen(), B = 1280, H = 640, c = document.createElement("canvas"); c.width = B; c.height = H; const f = Math.max(B / q.width, H / q.height), x = c.getContext("2d"); x.imageSmoothingQuality = "high"; x.drawImage(q, (B - q.width * f) / 2, (H - q.height * f) / 2, q.width * f, q.height * f); let g = .86, u; do { u = c.toDataURL("image/jpeg", g); g -= .12; } while (u.length > 7e5 && g > .4); return !(await sende("/api/foto", { bild: u, ...(nr ? { nr } : {}) })).fehler; } catch (f) { console.error(f); return false; }
}
