import { THREE, Bauer, misch } from "./basis.js"; import { tafel } from "./gelaende.js"; import { warte, zuId, merke } from "./util.js"; import { ruf } from "./firma.js"; import { V } from "./vorhaben.js";
/* Jedes laufende Vorhaben ist eine Mappe. Sie liegt bei dem, der gerade dran ist, und wird von Tisch zu Tisch getragen.
   Wo sie liegt, sagt das Änderungsprotokoll. Gespielt ist nur, wie sie dorthin kommt.
   Im Rückblick wird eine durchsichtige Kopie getragen (Schlüssel „nr*“), die echte Mappe bleibt immer liegen. */
const sl = v => v.kopie ? v.nr + "*" : v.nr;
export const SCHRITT = { Number: "#e0b268", Plan: "#3fa9ff", Review: "#ff8a4a", Approval: "#ffd24a", Execution: "#4fdc8c", "Sign-off": "#a98bff" };
export const bei = s => s.wer === "ich" ? "ich" : zuId(s.wer), station = v => (v.weg || []).find(s => !s.fertig) || null, unterwegs = () => V.liste.filter(v => v.id && v.weg && ["laeuft", "du"].includes(v.spalte) && station(v)).sort((a, b) => a.nr < b.nr ? 1 : -1);
const eins = a => a[Math.random() * a.length | 0], TAT = { Number: "assigns the number", Plan: "writes the plan", Review: "reviews", Approval: "entscheidet", Execution: "carries it out", "Sign-off": "signs it off" };
export const tut = s => s.wer === "ich" ? "is with you for approval" : `${ruf(bei(s)) || s.wer} ${TAT[s.was] || "is next"}`;
const NIMMT = {
  Plan: { pc: ["I'll write it. With -WhatIf first.", "Plan coming up. With a way back."], onprem: ["Give it here. I'll draw it on paper, then type it up.", "Will do. Step one: look."], network: ["Sure. I'll sketch the lines first."], alle: ["I'll do it. Give it here."] },
  security: ["Put it there. I'll find something.", "Thanks. I'll read it like someone who wants to break in.", "Good. Where's the back door? There always is one."], compliance: ["Thanks. I'll start with the footnotes.", "Gladly. Is there a way back? In writing?", "Put it down straight. No, straight."],
  leiter: ["Thanks. I'll turn it into five lines.", "With a condition, I assume? Thought so."],
  Execution: { pc: ["Yes! Back up, rebuild, check.", "Finally I get to click."], onprem: ["Then I'll get my tools.", "Good. I'll do it slowly and properly."], network: ["Here we go. Cables are sorted."], cloud: ["Oh! Something for me!"], alle: ["Will do."] },
  "Sign-off": { security: ["I'll try exactly what you didn't try."], compliance: ["I'll tick it off. With a ruler."], network: ["I'll measure again. Twice."], onprem: ["I'll press everything that can be pressed."], pc: ["I'll restart it once. Just to be safe."], alle: ["I'll take a look."] },
};
const nimmt = (was, id) => { const N = was === "Review" ? NIMMT[id] : was === "Approval" ? NIMMT.leiter : NIMMT[was]; return Array.isArray(N) ? eins(N) : eins(N && (N[id] || N.alle) || ["Thanks."]); };
const gibt = (s, nr) => ({ Plan: `New number: ${nr}. Will you write the plan?`, Review: bei(s) === "security" ? `The plan for ${nr} is ready. Could you look it over?` : `${nr} is clean on my side. Your turn.`, Approval: `${nr} has been reviewed. Your turn, ${ruf("leiter")}.`, Execution: `${nr} is approved. You can start.`, "Sign-off": `${nr} is done. Will you sign it off?` }[s.was] || `This is ${nr}.`);

const AB = Symbol("abgebrochen");
export class Mappen {
  /* o: { w, leute, amPlatz(id), geheZu(id, ort), platzFuer(id, frisch), folgen(mensch | null), sichtbar(), geraeusch(name, ort) } */
  constructor(o) { Object.assign(this, o); this.o = o; this.da = {}; this.warten = []; this.laeuft = null; const T = this.tisch = this.w.stelle(g => g.add(new Bauer(0).box(1.05, .06, .62, 0, .7, 0, "#a8794f").box(.07, .7, .07, -.44, 0, -.22, "#2b3350").box(.07, .7, .07, .44, 0, -.22, "#2b3350").box(.07, .7, .07, -.44, 0, .22, "#2b3350").box(.07, .7, .07, .44, 0, .22, "#2b3350").box(1.05, .02, .02, 0, .73, .31, "#ffd24a", { art: "licht" }).fertig()), 13.3, 0, -1.55, 0, ""); T.userData.mappen = true; }
  bauen(nr, was) {
    const kopie = nr.endsWith("*"); nr = nr.replace("*", ""); const g = new THREE.Group(), f = SCHRITT[was] || "#e0b268", k = new THREE.Group(); k.add(new Bauer(0).box(.44, .02, .58, 0, 0, 0, f).box(.4, .035, .53, .01, .02, 0, "#f6f8ff").box(.44, .02, .58, 0, .055, 0, misch(f, "#ffffff", .12)).box(.16, .022, .08, -.12, .055, -.32, f).fertig(false)); g.add(k); if (kopie) k.traverse(q => { if (q.isMesh) { const D = m => { m = m.clone(); m.transparent = true; m.opacity = .45; m.depthWrite = false; return m; }; q.material = Array.isArray(q.material) ? q.material.map(D) : D(q.material); q.castShadow = false; } });
    const t = tafel(.8, .4, 80); t.malen((x, a, b) => { x.fillStyle = kopie ? "#3a4468" : "#10162a"; x.beginPath(); x.roundRect(2, 2, a - 4, b - 4, 7); x.fill(); x.fillStyle = f; x.fillRect(2, 2, 5, b - 4); x.fillStyle = "#ffffff"; x.font = "800 29px Saira"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(nr, a / 2 + 3, b / 2 + 2); });
    const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: t.t, transparent: true, depthTest: false })); m.scale.set(.74, .37, 1); m.position.y = .42; m.renderOrder = 5; g.add(m); g.traverse(q => { q.userData.durchlaessig = true; }); return { g, k, m, was, kopie };
  }
  /* Platz einer Mappe auf einem Tisch, mehrere liegen übereinander */
  ablegen(nr, wo, was) {
    let M = this.da[nr]; if (!M || M.was !== was) { const neu = this.bauen(nr, was); if (M) this.weg(nr); M = this.da[nr] = { nr, ...neu }; this.w.szene.add(M.g); } else this.w.szene.attach(M.g); M.wo = wo; this.stapeln(); if (this.blickt === nr && !this.frei && !this.rueck) this.o.folgen(M.g);
  }
  stapeln() {
    const n = {}; for (const M of Object.values(this.da).sort((a, b) => a.nr < b.nr ? -1 : 1)) { if (M.traeger) continue; const i = n[M.wo] = (n[M.wo] ?? -1) + 1; if (M.wo === "ich") M.g.position.set(13.05 + (i % 2) * .5, .77 + (i >> 1) * .08, -1.55); else { const p = this.w.plaetze[M.wo]; if (!p) continue; const s = Math.sin(p.ry), c = Math.cos(p.ry), x = .55, z = .66 + .1; M.g.position.set(p.pos[0] + x * c + z * s, .79 + i * .08, p.pos[2] - x * s + z * c); } M.g.rotation.set(0, (M.wo === "ich" ? 0 : this.w.plaetze[M.wo].ry) + (i % 3 - 1) * .16, 0); M.g.scale.setScalar(1); M.m.scale.set(.74, .37, 1); M.m.position.y = .4; M.m.position.x = i * .78; }
  }
  nehmen(nr, m) { const M = this.da[nr]; if (!M) return; M.traeger = m.id; m.f.add(M.g); M.g.position.set(0, 1.06, .37); M.g.rotation.set(.5, 0, 0); M.m.position.set(0, 1.12, -.3); M.m.scale.set(1.1, .55, 1); m.f.userData.traegt = true; this.stapeln(); }
  geben(nr, m, wo, was) { const M = this.da[nr]; m.f.userData.traegt = false; if (!M) return; M.traeger = null; this.ablegen(nr, wo, was || M.was); }
  weg(nr) { const M = this.da[nr]; if (!M) return; if (M.traeger && this.leute[M.traeger]) this.leute[M.traeger].f.userData.traegt = false; M.g.removeFromParent(); delete this.da[nr]; }
  /* Protokoll und Büro abgleichen. Hat sich eine Station geändert, geht jemand los */
  abgleich() {
    if (!V.da) return; const L = unterwegs(), alt = this.erst ? null : merke.lies("mappen", {}); this.erst = true;
    for (const v of L) { const s = station(v), wo = bei(s), M = this.da[v.nr], frueher = alt && typeof alt === "object" && alt[v.nr]; if (!M) { const i = frueher ? v.weg.findIndex(x => x.was === frueher.was && bei(x) === frueher.wo) : -1, j = v.weg.indexOf(s); if (i >= 0 && i < j) { this.ablegen(v.nr, frueher.wo, frueher.was); this.warten.push({ v, von: i, bis: j }); } else this.ablegen(v.nr, wo, s.was); }
      else if ((M.wo !== wo || M.was !== s.was) && !M.traeger && !this.warten.some(x => x.v.nr === v.nr) && !(this.laeuft && this.laeuft.nr === v.nr)) { const i = v.weg.findIndex(x => x.was === M.was && bei(x) === M.wo), j = v.weg.indexOf(s); if (i >= 0 && i < j) this.warten.push({ v, von: i, bis: j }); else this.ablegen(v.nr, wo, s.was); } }
    for (const nr in this.da) if (!this.da[nr].kopie && !L.some(v => v.nr === nr) && !(this.laeuft && this.laeuft.nr === nr)) { this.warten = this.warten.filter(x => x.v.nr !== nr); this.weg(nr); }
    merke.setze("mappen", Object.fromEntries(L.map(v => [v.nr, { wo: bei(station(v)), was: station(v).was }])));
  }
  async bereit(...ids) { for (let i = 0; i < 80; i++) { if (ids.every(i => !this.leute[i].beschaeftigt)) return true; await warte(200); } return false; }
  los(m) { if (m.ort.belegt === m.id) m.ort.belegt = null; m.gegenueber = null; }
  /* Vor dem Schreibtisch von jemandem stehen und ihn ansehen */
  vorm(id, reihe = 0) { const p = this.w.plaetze[id], s = Math.sin(p.ry), c = Math.cos(p.ry); for (const [x, z] of [[.55, 1.75], [0, 1.8], [-.6, 1.75], [1.5, .9], [-1.5, .9], [1.4, 0], [-1.4, 0]].slice(reihe)) { const q = [p.pos[0] + x * c + z * s, 0, p.pos[2] - x * s + z * c]; if (this.w.gitter.frei(q[0], q[2])) return { pos: q, ry: Math.atan2(p.pos[0] - q[0], p.pos[2] - q[2]), haltung: "stehen", raum: "halle" }; } return { ...this.w.besuch[id], raum: "halle" }; }
  /* Eine Übergabe: holen, tragen, sagen, ablegen. an "ich": auf den Tisch am Aufzug */
  /* Alles Warten in einer Übergabe endet sofort, wenn sie abgebrochen wird */
  async pause(p) { const x = await Promise.race([p, this.stopp]); if (x === AB) throw AB; return x; }
  beginnen(nr) { this.laeuft = { nr }; this.aus = false; this.stopp = new Promise(r => { this.halt = () => { this.aus = true; r(AB); }; }); this.ruhe = new Promise(r => { this.still = r; }); }
  enden() { this.laeuft = null; this.still(); }
  abbrechen() { this.dran = (this.dran || 0) + 1; this.blickt = null; if (this.rueck) this.halt(); }
  /* Die Kamera geht dorthin, wo die Mappe wirklich liegt, und bleibt bei ihr, auch wenn sie gerade getragen wird. false: Sie ist nicht mehr im Haus */
  ansehen(nr) { this.abbrechen(); this.frei = false; const M = this.da[nr]; if (!M) return false; this.blickt = nr; this.o.folgen(M.g); return true; }
  async uebergabe(v, a, s, eile = 1) {
    const zuDir = bei(s) === "ich", b = zuDir ? null : bei(s), A = this.leute[a], B = b && this.leute[b], k = sl(v), M = this.da[k]; if (!A || !M || b && !B) { this.ablegen(k, bei(s), s.was); return; } if (a === b) { M.traeger = null; this.ablegen(k, b, s.was); return; } const wer = [a, ...(b ? [b] : [])]; if (!await this.pause(this.bereit(...wer))) { this.ablegen(k, bei(s), s.was); return; }
    wer.forEach(i => { this.leute[i].beschaeftigt = true; this.los(this.leute[i]); }); A.tempo = 1.25 * eile; if (B) B.tempo = 1.5 * eile; try {
      if (this.rueck && !this.frei) this.o.folgen(A); const start = M.wo === "ich" ? { pos: [13.2, 0, -.72], ry: Math.PI, haltung: "stehen", raum: "halle" } : this.vorm(M.wo); if (Math.hypot(A.f.position.x - start.pos[0], A.f.position.z - start.pos[2]) > 1.1) await this.pause(Promise.race([A.gehe(start), warte(14000)])); this.nehmen(k, A); this.o.geraeusch("papier", A.f.position); await this.pause(warte(260 / eile));
      if (B) { const heim = Math.hypot(B.f.position.x - this.w.plaetze[b].pos[0], B.f.position.z - this.w.plaetze[b].pos[2]) > .3 ? B.gehe(this.w.plaetze[b]) : Promise.resolve(); await this.pause(Promise.race([Promise.all([A.gehe(this.vorm(b)), heim]), warte(20000)])); if (!B.pfad.length) B.haltung = "sitzen"; A.gegenueber = B; B.gegenueber = A; await this.pause(A.sagt(gibt(s, v.nr), 2500 / eile)); this.geben(k, A, b, s.was); this.o.geraeusch("papier", B.f.position); if (!B.pfad.length) B.haltung = "tippen"; const n = nimmt(s.was, b); await this.pause(B.sagt(n, (1500 + n.length * 38) / eile)); }
      else { await this.pause(Promise.race([A.gehe({ pos: [13.2, 0, -.72], ry: Math.PI, haltung: "stehen", raum: "halle" }), warte(20000)])); this.geben(k, A, "ich", s.was); this.o.geraeusch("papier", A.f.position); A.blick = .5; await this.pause(A.sagt(`${v.nr} is ready for you.`, 2600 / eile)); }
    } finally { A.f.userData.traegt = false; if (this.da[k] && this.da[k].traeger) { this.da[k].traeger = null; this.ablegen(k, bei(s), s.was); } for (const i of wer) { const m = this.leute[i]; m.gegenueber = null; m.tempo = 1; m.beschaeftigt = false; if (this.aus) m.blase = null; } if (B && !this.amPlatz(b)) setTimeout(() => { if (!B.beschaeftigt) this.o.geheZu(b, this.o.platzFuer(b, true)); }, 4200); this.o.geheZu(a, this.o.platzFuer(a, true)); }
  }
  /* Wer trägt von Station i nach i + 1? Freigaben holt und bringt immer Leo */
  async strecke(v, von, bis, sag, eile) {
    for (let i = von; i < bis; i++) { const s = v.weg[i], z = v.weg[i + 1]; sag && sag(i + 1); if (z.was === "Approval") { await this.uebergabe(v, bei(s), { ...z, wer: "default" }, eile); if (z.wer === "ich") await this.uebergabe(v, "leiter", z, eile); } else if (s.was === "Approval") await this.uebergabe(v, "leiter", z, eile); else await this.uebergabe(v, bei(s), z, eile); }
  }
  /* Ruft die Regie auf, wenn sonst niemand redet */
  async weiter() { if (this.laeuft) return false; const n = this.warten.shift(); if (!n) return false; this.beginnen(n.v.nr); try { await this.strecke(n.v, n.von, n.bis); } catch (f) { if (f !== AB) throw f; } finally { this.enden(); this.abgleich(); } return true; }
  /* Auf Wunsch: der bisherige Weg als Rückblick, getragen wird eine Kopie. Eine echte Übergabe geht vor, dann kommt false */
  async zeigen(nr, sag) {
    const v = V.liste.find(x => x.nr === nr); if (!v || !v.weg || this.laeuft && !this.rueck) return false; this.abbrechen(); const ich = this.dran; if (this.laeuft) await this.ruhe; if (ich !== this.dran) return true; if (this.laeuft) return false;
    const j = v.weg.findIndex(s => !s.fertig), ende = j < 0 ? v.weg.length - 1 : j, V2 = { ...v, kopie: true }, k = sl(V2); this.beginnen(nr); this.rueck = true; this.frei = false;
    try { this.ablegen(k, bei(v.weg[0]), v.weg[0].was); sag && sag(0); this.o.folgen(this.da[k].g); await this.pause(warte(1500)); await this.strecke(V2, 0, ende, sag, 1.45); sag && sag(ende, true); await this.pause(warte(1500)); }
    catch (f) { if (f !== AB) throw f; }
    finally { this.rueck = false; this.weg(k); this.enden(); if (ich === this.dran) { const M = this.da[nr]; if (M) this.blickt = nr; if (!this.frei) this.o.folgen(M ? M.g : null); } this.abgleich(); } return true;
  }
  tick(t) { for (const M of Object.values(this.da)) M.m.material.opacity = M.kopie ? .75 : M.traeger ? 1 : .92; for (const M of Object.values(this.da)) if (!M.traeger) M.m.position.y = .4 + Math.sin(t * 1.6 + parseInt(M.nr, 10)) * .02; }
}
