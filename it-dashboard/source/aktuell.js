import { el, S, warte, holeJson, sende } from "./util.js";
/* Neue Version: das Fenster mit den Neuerungen und dem Knopf. Texte von GitHub werden nur als Text gezeigt, nie als HTML. */
let d = null; export const amPc = () => ["localhost", "127.0.0.1"].includes(location.hostname);
export async function neueVersion(melde) {
  if (d || document.querySelector("dialog[open]")) return; let n; try { n = await holeJson("/api/update"); } catch { melde("The dashboard is not answering. Start it again."); return; } if (!n.version) { melde("You have the newest version."); return; }
  const zu = () => d && !laeuft && d.close(), meld = el("p", { k: "meld ruhig", role: "status" }); let laeuft = false;
  const los = el("button", { type: "button", k: "ja", disabled: !amPc(), onclick: async () => {
    laeuft = true; los.disabled = spaeter.disabled = schliessen.disabled = true; meld.textContent = "Downloading and checking ...";
    const { fehler } = await sende("/api/update", { version: n.version }); if (fehler) { laeuft = false; los.disabled = spaeter.disabled = schliessen.disabled = false; meld.textContent = fehler; return; }
    meld.textContent = "Backing up, replacing, restarting. Please leave this page open."; let weg = false;
    for (let i = 0; i < 220; i++) { await warte(1000); try { const a = await fetch("/api/version", { cache: "no-store" }); if (!a.ok) continue; const v = (await a.json()).version; if (v === n.version || weg) { await warte(1500); location.reload(); return; } } catch { weg = true; } }
    laeuft = false; schliessen.disabled = false; meld.textContent = "This is taking unusually long. Reload the page. If nothing appears, start the dashboard with the shortcut on your desktop.";
  } }, "Update now"), spaeter = el("button", { type: "button", k: "nein", onclick: zu }, "Later"), schliessen = el("button", { type: "button", k: "still zu", onclick: zu }, "Close");
  const liste = n.neues.map(v => el("section", {}, el("h3", {}, `${v.version}`, v.datum ? el("small", {}, ` ${v.datum}`) : null), v.teile.map(t => [t.titel ? el("h4", {}, t.titel) : null, el("ul", {}, t.punkte.map(p => el("li", {}, p)))])));
  d = el("dialog", { k: "fenster mappe brief aktuell", "aria-labelledby": "ak-t", oncancel: e => { if (laeuft) e.preventDefault(); }, onclose: () => { d.remove(); d = null; }, onclick: e => { if (e.target === d) zu(); } }, el("div", {},
    el("header", {}, el("b", { k: "nr" }, "New"), el("div", {}, el("h2", { id: "ak-t" }, `Version ${n.version}`), el("p", { k: "hin" }, `You have ${n.ist}.`)), schliessen),
    el("div", { k: "blatt" }, el("div", { k: "bogen" }, liste.length ? liste : el("p", {}, "The list of changes could not be loaded. You can still update.")),
      n.eigene.length ? el("p", { k: "hin" }, `You changed these program files yourself. They will be replaced, your copies are kept in the backup: ${n.eigene.join(", ")}`) : null,
      el("p", { k: "hin" }, "Your settings, login, devices, reports and chats stay as they are. Everything that is replaced is backed up first. If the new version does not start, the old one comes back by itself. Afterwards you sign in again."),
      amPc() ? null : el("p", { k: "hin" }, "You can only update on the PC the dashboard runs on.")),
    el("div", { k: "knoepfe" }, meld, spaeter, los)));
  document.body.append(d); d.showModal(); d.querySelector(".blatt").scrollTop = 0;
}
/* Was nach einem Update zu sagen ist */
export function nachricht(voll) {
  const u = S.stand && S.stand.update, e = u && u.ergebnis, a = u && u.anweisungen; if (!e && !a) return null; const namen = l => l.map(i => voll(i === "default" ? "leiter" : i)).join(", ");
  if (e && e.stand !== "gut") return { id: "e" + e.zeit, titel: "The update did not work", text: e.stand === "zurueck" ? `Your previous version ${e.von} is running again. Nothing was lost.` : "The old files could not be put back completely. They are in the folder “backup” of the dashboard.", schlimm: true };
  const text = [e && e.plugin ? "If you decide in Telegram: restart Hermes too." : "", a && a.erneuert.length ? `New instructions for: ${namen(a.erneuert)}. They apply from the next chat.` : "", a && a.eigene.length ? `Unchanged, because they have instructions of their own: ${namen(a.eigene)}.` : ""].filter(Boolean).join(" ");
  /* Kommt die Nachricht von den Anweisungen erst nach „Verstanden“, wird sie noch gezeigt */
  return { id: `v${S.stand.version}${a && a.erneuert.length + a.eigene.length ? "a" : ""}`, titel: `Version ${S.stand.version} is running`, text: text || "Everything went well." };
}
