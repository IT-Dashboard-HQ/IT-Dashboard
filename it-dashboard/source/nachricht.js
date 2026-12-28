/* Zerlegt eine Nachricht des IT-Leiters: Was musst du tun, was ist eine Warnung, was eine Frage an dich, was nur Text.
   Hier wird nichts gekürzt: Eine Bitte steht immer mit allen Bedingungen da, auch wenn der Rest eingeklappt ist. */
const NICHTS = /^(?:nichts|nothing|none|keiner?|gar nichts)\b/i, KOPF = /^\**\s*(?:Dein Teil|Your part|Für dich|For you)\**\s*(?:\((nötig|needed|freiwillig|optional)\))?\s*\**\s*:\s*\**\s*/i;
/* „Mehr dazu? Frag: …“ ist ein Vorschlag, was du fragen könntest. Es ist keine Frage an dich */
const MEHR = /^\**\s*(?:Mehr dazu\?\s*Frag|(?:Want (?:to know )?)?More\?\s*Ask)\**\s*:\s*\**\s*(\S.*)$/i;
export const BRAUCHT = /ich brauche von dir|brauche (?:ich )?deine? (?:freigabe|entscheidung|ok\b)|wart(?:et|en)(?: noch| nur| jetzt)* auf (?:dein|dich)|(?<![„"“‚»])dein teil\b(?!\W{0,16}(?:nichts|keiner))|sag(?:e)? (?:mir )?bescheid|i need (?:from you|your)|waiting for you\b|waiting for your|(?<!["“„])your part\b(?!\W{0,16}(?:nothing|none))|let me know/i;
/* Warnungen, Sperren und Ablehnungen. Solche Nachrichten werden nie zu einer Zeile. */
const WARNWORT = /⚠|⛔|❌|\b(?:Warnung|Vorfall|Regelversto(?:ß|ss)|WARNING|incident)\b|(?<!\b(?:keine?n?|ohne|null|0|no|without) )\b(?:Fehler|errors?)\b|fehlgeschlagen|gescheitert|abgelehnt|abgebrochen|angehalten|zurückgenommen|nicht geklappt|umgangen|\b(?:failed|rejected|declined|aborted|withdrawn|bypassed)\b/i;
/* „Vorfall … ins Handbuch eingetragen“ meldet nur einen Eintrag. Beginnt die Zeile damit oder steht noch ein anderes Warnwort da, bleibt sie rot. */
const EINTRAG = /\b(?:eingetragen|nachgetragen|vermerkt|dokumentiert|ins? (?:das )?(?:Handbuch|Merkheft|Protokoll)|in (?:die|den) Vorfällen?|recorded|added to the (?:handbook|log))\b/i, VORN = /^[\s>*_#•-]*(?:\d+[.)]\s*)?(?:Neuer |Achtung,? )?(?:Vorfall|incident)\b\W{0,4}[:–—-]/i;
export const WARNT = { test: s => { s = s.replace(/`[^`\n]*`/g, " "); if (EINTRAG.test(s) && !VORN.test(s)) s = s.replace(/\b(?:Vorfall|incident)\b/gi, ""); return /\bBLOCKED\b/.test(s) || WARNWORT.test(s); } };
const WAHL = /^\s*(?:[-*•]\s+)?\**([a-h])\)\**\s+(.+)$/, JA = /schreib\W{0,4}ja\b|sag\W{0,4}ja\b|(?:write|say|reply)\W{0,4}yes\b|^\W*(?:soll(?:en)?|passt|darf|dürfen|möchtest|willst|ist das|stimmt|should|shall|is this|is that|may|do you want|would you|does (?:this|that))\b/i;
/* Eine Bitte, die an deinen Assistenten geht und nicht an dich */
const CLAUDE = /^\W*(?:gib|reich|schick|sende?|leite?|give|pass|send|forward|hand)\b.{0,24}\bClaude\b|^\W*(?:für|for) Claude\b|^\W*Claude (?:liefert|baut|bekommt|braucht|delivers|builds|needs)\b/i;
export const blank = s => s.replace(/^[\s>*_#•-]+|[\s*_]+$/g, "").replace(/\*\*/g, "");
const zeileZu = s => WAHL.test(s) || /^\s*\|/.test(s);
export function teile(text) {
  /* Absätze. Eine Zeile, die mit „Dein Teil“ beginnt, und Punkte, die auf dich warten, stehen für sich */
  const A = []; let auf = null, zaun = false; for (const z of text.replace(/\r/g, "").split("\n")) {
    if (z.trim().startsWith("```")) { if (!zaun) A.push(auf = []); auf.push(z); zaun = !zaun; if (!zaun) auf = null; continue; } if (zaun) { auf.push(z); continue; }
    if (!z.trim()) { auf = null; continue; } if (MEHR.test(z.trim())) { A.push([z]); auf = null; continue; } if (KOPF.test(z.trim()) || /^\s*(?:[-*•]|\d+[.)])\s/.test(z) && BRAUCHT.test(z)) auf = null; if (!auf) A.push(auf = []); auf.push(z); }
  const aus = []; for (let i = 0; i < A.length; i++) { let t = A[i].join("\n"); const roh = t.trim(), k = roh.match(KOPF);
    if (roh.startsWith("```") || /^\|/.test(roh)) { aus.push({ art: "text", text: t }); continue; }
    const mehr = roh.match(MEHR); if (mehr) { aus.push({ art: "mehr", text: blank(mehr[1]).replace(/^[\u201e\u201c"]+|[\u201c\u201d"]+$/g, "") }); continue; }
    if (k) { let rest = roh.slice(k[0].length).trim(); if (!rest && A[i + 1]) rest = A[++i].join("\n").trim(); const muss = /^n.tig$|needed/i.test(k[1] || "") ? "ja" : k[1] ? "nein" : "";
      if (NICHTS.test(blank(rest))) { const m = rest.match(/^[^.!?\n]*?(?:[.!?—–:]|$)\s*([\s\S]*)$/), dazu = (m ? m[1] : "").trim(); aus.push(dazu.length > 12 && /[?]|\b(?:tell|say|let me|sag|schreib|nenn|if you|wenn du|falls du)\b/i.test(dazu) ? { art: "tun", muss: "nein", text: dazu[0].toUpperCase() + dazu.slice(1) } : { art: "nichts", text: "" }); } else if (rest) aus.push({ art: CLAUDE.test(blank(rest)) && !/\b(?:und du|and you|dann du|deine Freigabe|your approval)\b/i.test(rest) ? "claude" : "tun", muss, text: rest[0].toUpperCase() + rest.slice(1) }); continue; }
    if (BRAUCHT.test(roh)) { aus.push({ art: "tun", muss: "", still: true, roh: t, text: roh.replace(/^(?:[-*•]|\d+[.)])\s+/, "") }); continue; }
    if (roh.split("\n").some(z => WARNT.test(z) && !zeileZu(z) && !/\?\W*$/.test(z))) { aus.push({ art: "acht", text: t }); continue; }
    aus.push({ art: "text", text: t }); }
  /* Steht ausdrücklich da, was nötig ist, genügt dieser eine Kasten */
  if (aus.some(b => b.art === "tun" && !b.still || b.art === "claude")) aus.forEach((b, i) => { if (b.still) aus[i] = { art: "text", text: b.roh }; });
  /* Die letzte Frage an dich, mit ihren Antworten a) b) c). Nur wenn oben nicht schon steht, was zu tun ist */
  if (!aus.some(b => b.art === "tun" || b.art === "claude")) for (let i = aus.length - 1; i >= Math.max(0, aus.length - 8); i--) { const b = aus[i]; if (b.art !== "text" || !b.text.includes("?")) continue; const Z = b.text.split("\n"), f = Z.findLastIndex(z => z.includes("?") && !WAHL.test(z)); if (f < 0) continue;
    const vor = Z.slice(0, f), wahl = [], rest = []; for (const z of Z.slice(f + 1)) { const m = z.match(WAHL); m ? wahl.push([m[1], m[2]]) : rest.push(z); } let j = i + 1; for (; j < aus.length && aus[j].art === "text"; j++) { const Y = aus[j].text.split("\n"), W = Y.map(z => z.match(WAHL)); if (!W.some(Boolean)) break; W.forEach((m, n) => m ? wahl.push([m[1], m[2]]) : rest.push(Y[n])); }
    let frage = Z[f], davor = ""; const einer = !wahl.length && frage.match(/^([\s\S]*[.!:])(?:\s+|(?=\p{Lu}))([^.!?]*\?[\s\S]*)$/u); if (einer && einer[1].length > 60) { davor = einer[1]; frage = einer[2]; } if (wahl.length === 0 && [...frage.matchAll(/\b([a-h])\)\s+(.+?)(?=\s+[b-h]\)\s|$)/g)].length > 1) { const p = frage.search(/\ba\)\s/); wahl.push(...[...frage.slice(p).matchAll(/\b([a-h])\)\s+(.+?)(?=\s+[b-h]\)\s|$)/g)].map(m => [m[1], m[2]])); frage = frage.slice(0, p); }
    const nach = aus.slice(j).map(b => b.text).join("\n"), neu = []; const v = [...vor, davor].filter(z => z.trim()).join("\n"); if (v) neu.push({ art: "text", text: v }); neu.push({ art: "frage", text: frage.trim(), wahl: wahl.filter(([, t]) => /[\p{L}\d]/u.test(t)), ja: !wahl.length && (JA.test(blank(frage)) || JA.test(nach) || JA.test(rest.join(" "))) }); if (rest.join("").trim()) neu.push({ art: "text", text: rest.join("\n") }); aus.splice(i, j - i, ...neu); break; }
  /* Zusammenfassungen: drei oder mehr Zeilen der Form „Überschrift: Inhalt“ */
  const P = s => s.trim().match(/^(?:[-*•]\s+)?\**([\p{Lu}][\p{L}\d /&'’-]{2,28}?):\**\s+(.+)$/u), zeilen = b => b.art === "text" ? b.text.split("\n").filter(z => z.trim()) : [];
  for (let i = 0; i < aus.length; i++) { let j = i; const L = []; while (j < aus.length && zeilen(aus[j]).length && zeilen(aus[j]).every(P)) L.push(...zeilen(aus[j++]).map(P)); if (L.length >= 3) aus.splice(i, j - i, { art: "liste", paare: L.map(m => [m[1], m[2].replace(/^\**\s*/, "")]), text: L.map(m => m[0]).join("\n") }); else if (j > i) i = j - 1; }
  return aus;
}
