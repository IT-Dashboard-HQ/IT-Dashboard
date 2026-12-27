import { THREE, Bauer } from "./basis.js"; import { figur, pose, gesicht, brille, LOOK } from "./figuren3d.js"; import { merke } from "./util.js";
/* Die Figur des Geschäftsführers: im Spiegel einstellbar, läuft mit den Pfeiltasten oder zu dem, was man anklickt. */
export const AUSSEHEN = {
  haut: { name: "Skin", farben: ["#f3cdb0", "#e2b08c", "#c98e69", "#a06a49", "#7d5039", "#5a3a2a"] },
  frisur: { name: "Hairstyle", wahl: { kurz: "Short", scheitel: "Side parting", wellig: "Wavy", undercut: "Undercut", lang: "Long", kappe: "Cap", glatze: "Bald" } },
  haar: { name: "Hair colour", farben: ["#1f191c", "#46302a", "#7a4f30", "#b5803f", "#e8d19a", "#a33f24", "#9aa0ab"] },
  bart: { name: "Beard", wahl: { ohne: "None", stoppel: "Stubble", voll: "Full beard", kinn: "Goatee" } },
  brille: { name: "Glasses", wahl: { ohne: "None", eckig: "Square", rund: "Round" } },
  oben: { name: "Top", wahl: { sakko: "Jacket", hoodie: "Hoodie", hemd: "Shirt", weste: "Vest" } },
  farbe: { name: "Colour", farben: ["#20283f", "#2f5d8a", "#1f6f63", "#7a2f43", "#5a45a8", "#c9553f", "#e9e2d2", "#3a3d46"] },
};
export const VORGABE = { haut: "#e2b08c", frisur: "scheitel", haar: "#46302a", bart: "stoppel", brille: "ohne", oben: "sakko", farbe: "#20283f" };
export const lesen = () => ({ ...VORGABE, ...merke.lies("ich", {}) });
const ton = (f, v) => "#" + new THREE.Color(f).multiplyScalar(v).getHexString();
export function look(a) {
  const H = a.haar, H2 = ton(H, 1.35), H0 = ton(H, .72), F = a.farbe, F0 = ton(F, .72), F1 = ton(F, 1.4), hell = a.oben === "hemd" ? F : a.oben === "weste" ? "#f3f1ea" : F, sak = a.oben === "sakko";
  return { haut: a.haut, aermel: hell, hose: a.oben === "hoodie" ? "#39465f" : "#262b3a", schuh: a.oben === "hoodie" ? "#f2f4f8" : "#6b4227", rumpf: hell, breit: 1.03, hochgekrempelt: a.oben === "hemd", krempel: F1,
    kopf(k) {
      gesicht(k, a.haut, { ohneAugen: a.brille !== "ohne", braue: a.frisur === "glatze" ? "#4a3a30" : H0, nase: ton(a.haut, .95) });
      if (a.frisur === "kurz") k.box(.32, .1, .28, 0, .26, -.01, H).box(.29, .06, .26, 0, .35, 0, H2).box(.325, .15, .12, 0, .13, -.105, H0);
      if (a.frisur === "scheitel") k.box(.325, .17, .25, 0, .16, -.04, H0).box(.33, .09, .31, 0, .285, 0, H).box(.21, .08, .31, .055, .355, 0, H2, { rz: -.08 }).box(.16, .07, .06, .06, .27, .147, H, { rz: -.2 });
      if (a.frisur === "wellig") { k.box(.33, .17, .26, 0, .15, -.04, H0); [[0, .36, 0, .14], [-.12, .33, .03, .1], [.12, .34, .02, .11], [-.06, .34, .11, .09], [.07, .35, .1, .09], [-.16, .25, -.03, .08], [.16, .25, -.03, .08], [0, .28, -.15, .12]].forEach(([x, y, z, r], i) => k.kugel(r, x, y, z, i % 3 ? H : H2)); }
      if (a.frisur === "undercut") k.box(.32, .14, .26, 0, .17, -.035, H0).box(.29, .09, .3, 0, .3, 0, H).box(.24, .09, .28, .02, .38, .02, H2, { rx: -.12 }).box(.2, .07, .08, .03, .33, .14, H);
      if (a.frisur === "lang") k.box(.34, .34, .22, 0, .02, -.06, H0).box(.33, .09, .31, 0, .285, 0, H).box(.05, .26, .12, -.17, .02, .05, H).box(.05, .26, .12, .17, .02, .05, H).box(.26, .06, .28, 0, .36, 0, H2).box(.28, .16, .1, 0, -.1, -.14, H0);
      if (a.frisur === "kappe") k.box(.32, .12, .24, 0, .14, -.045, H0).box(.335, .13, .31, 0, .27, -.005, F).box(.28, .03, .17, 0, .275, .2, F0).box(.07, .06, .015, 0, .315, .153, "#e0b268");
      if (a.bart === "stoppel") k.box(.29, .075, .05, 0, -.004, .125, ton(a.haut, .74)).box(.03, .13, .15, -.15, 0, .05, ton(a.haut, .78)).box(.03, .13, .15, .15, 0, .05, ton(a.haut, .78)).box(.12, .018, .016, 0, .088, .146, ton(a.haut, .74)).box(.09, .016, .02, 0, .058, .15, "#8a4a3e");
      if (a.bart === "voll") k.box(.33, .13, .2, 0, -.02, .065, H0).box(.24, .07, .06, 0, -.055, .13, H).box(.17, .03, .03, 0, .085, .15, H0).box(.08, .016, .02, 0, .062, .172, "#8a4a3e");
      if (a.bart === "kinn") k.box(.13, .08, .05, 0, -.03, .135, H0).box(.13, .022, .022, 0, .086, .15, H0);
      if (a.brille !== "ohne") brille(k, a.brille === "rund" ? "#d9ab4a" : "#15161c", a.brille === "rund");
    },
    koerper(b) {
      if (sak) b.box(.19, .5, .03, 0, .06, .125, "#f3f1ea").box(.07, .12, .035, 0, .46, .13, a.haut).box(.07, .44, .035, -.12, .1, .13, F0, { rz: -.1 }).box(.07, .44, .035, .12, .1, .13, F0, { rz: .1 }).box(.09, .045, .02, -.16, .36, .137, "#e0b268").box(.4, .045, .27, 0, 0, 0, "#4a3022");
      if (a.oben === "hoodie") b.box(.32, .12, .2, 0, .5, -.06, F0).box(.28, .13, .02, 0, .08, .128, F0).box(.012, .16, .012, -.05, .36, .137, "#f2f4f8", { r: 0 }).box(.012, .13, .012, .05, .39, .137, "#f2f4f8", { r: 0 }).box(.14, .1, .015, 0, .26, .13, "#e0b268").box(.08, .05, .02, 0, .285, .131, F);
      if (a.oben === "hemd") { b.box(.05, .54, .02, 0, .02, .128, F1).box(.1, .1, .03, 0, .47, .125, a.haut).box(.09, .05, .03, -.08, .5, .125, F1, { rz: .4 }).box(.09, .05, .03, .08, .5, .125, F1, { rz: -.4 }); for (let i = 0; i < 4; i++) b.box(.02, .02, .012, 0, .08 + i * .1, .14, "#f3f1ea", { r: 0 }); b.box(.4, .05, .27, 0, 0, 0, "#4a3022").box(.06, .045, .02, 0, .003, .137, "#e0b268"); }
      if (a.oben === "weste") { b.box(.425, .47, .264, 0, .02, 0, F).box(.12, .3, .02, 0, .27, .13, "#f3f1ea").box(.05, .3, .025, 0, .22, .138, "#8f2f3f").box(.065, .05, .03, 0, .5, .13, "#8f2f3f"); for (let i = 0; i < 3; i++) b.box(.02, .02, .015, .045, .05 + i * .07, .138, "#e0b268", { r: 0 }); b.box(.425, .04, .266, 0, 0, 0, "#23202a"); }
    },
    links(q) { q.box(.13, .035, .13, 0, .03, 0, "#e0b268").box(.07, .05, .02, 0, .02, .066, "#11131a"); },
  };
}
export class Ich {
  constructor() { this.a = lesen(); this.haltung = "stehen"; this.blick = 0; this.pfad = []; this.richtung = null; this.welt = null; this.bauen(); }
  get name() { return "You"; }
  bauen() { const alt = this.f; LOOK.ich = look(this.a); this.f = figur("ich"); this.f.traverse(o => { o.userData.durchlaessig = true; }); if (alt) { this.f.position.copy(alt.position); this.f.rotation.y = alt.rotation.y; for (let i = 0; i < 30; i++) pose(this.f, this.haltung, 1); if (alt.parent) { alt.parent.add(this.f); alt.removeFromParent(); } } }
  anziehen(a) { this.a = { ...a }; merke.setze("ich", this.a); this.bauen(); }
  in(welt, [x, , z], blick) { this.welt = welt; welt.szene.add(this.f); this.f.position.set(x, 0, z); this.blick = this.f.rotation.y = blick; this.pfad = []; this.dann = null; if (this.fertig) { const f = this.fertig; this.fertig = null; f(false); } this.sitz = null; this.haltung = "stehen"; }
  /* Hingehen. platz: { pos, ry, haltung } wird am Ende eingenommen. */
  gehe(ziel, platz) { this.aufstehen(); const p = this.f.position, w = this.welt.gitter.weg([p.x, p.z], [ziel[0], ziel[2]]); if (!(platz && platz.haltung) && w.length > 1 && !this.welt.gitter.frei(ziel[0], ziel[2])) w.pop(); this.pfad = w; this.dann = platz; return new Promise(r => { this.fertig && this.fertig(false); this.fertig = r; }); }
  aufstehen() { if (this.sitz) { const p = this.sitz.raus || this.welt.gitter.naechste(this.f.position.x, this.f.position.z); if (p && !this.sitz.raus) { const g = this.welt.gitter; this.pfad = [[g.x0 + (p[0] + .5) * g.s, g.z0 + (p[1] + .5) * g.s]]; } this.sitz = null; } this.haltung = "stehen"; }
  setzen(platz) { this.f.position.set(...platz.pos); this.blick = platz.ry; this.haltung = platz.haltung; this.sitz = platz; }
  /* richtung: [x, z] aus den Pfeiltasten, in Bodenkoordinaten, oder null */
  tick(t, dt) {
    if (!this.welt) return; const p = this.f.position, R = this.richtung, g = this.welt.gitter;
    if (R) { if (this.fertig) { const f = this.fertig; this.fertig = null; f(false); } if (this.sitz) { this.aufstehen(); if (this.pfad[0]) p.set(this.pfad[0][0], 0, this.pfad[0][1]); } this.pfad = []; this.blick = Math.atan2(R[0], R[1]); const s = dt * 3.6, x = p.x + R[0] * s, z = p.z + R[1] * s; if (!g.frei(p.x, p.z)) { const n = g.naechste(p.x, p.z); if (n) p.lerp(new THREE.Vector3(g.x0 + (n[0] + .5) * g.s, 0, g.z0 + (n[1] + .5) * g.s), Math.min(1, dt * 8)); } else if (g.frei(x, z)) { p.x = x; p.z = z; } else if (g.frei(x, p.z)) p.x = x; else if (g.frei(p.x, z)) p.z = z; this.haltung = "gehen"; }
    else if (this.pfad.length) { const [x, z] = this.pfad[0], dx = x - p.x, dz = z - p.z, l = Math.hypot(dx, dz), s = dt * (this.eile ? 5.6 : 3.8); this.haltung = "gehen"; if (l > .04) this.blick = Math.atan2(dx, dz); if (l <= s) { p.x = x; p.z = z; this.pfad.shift(); if (!this.pfad.length) { this.haltung = "stehen"; if (this.dann) { if (this.dann.haltung) this.setzen(this.dann); else this.blick = this.dann.ry; this.dann = null; } const f = this.fertig; this.fertig = null; f && f(true); } } else { p.x += dx / l * s; p.z += dz / l * s; } }
    else if (this.haltung === "gehen") this.haltung = "stehen";
    let w = this.blick - this.f.rotation.y; w = Math.atan2(Math.sin(w), Math.cos(w)); this.f.rotation.y += w * Math.min(1, dt * 11); pose(this.f, this.haltung, t);
  }
  kopfPunkt() { return new THREE.Vector3(0, ["tippen", "sitzen", "sofa"].includes(this.haltung) ? 1.62 : 1.98, 0).add(this.f.position); }
}
