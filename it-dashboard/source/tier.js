import { THREE, Bauer } from "./basis.js";
/* Bürokater Ping: streift durch den Gang, sitzt am warmen Switch, schläft am liebsten. */
const ORTE = [[-10.4, 1.7], [-8.1, 1], [-3.9, 1.8], [-.6, 2.3], [2.9, 2.2], [6.2, .5], [7.4, .35], [11, 1.4], [4.6, 1.8]];
export class Kater {
  constructor(w) {
    const f = "#e08a3c", h = "#f6e3c8", g = this.g = new THREE.Group(), leib = this.leib = new THREE.Group(); g.add(leib);
    leib.add(new Bauer(0).box(.17, .16, .4, 0, .13, 0, f).box(.175, .05, .06, 0, .245, .05, "#b8652a").box(.175, .05, .06, 0, .245, -.08, "#b8652a").box(.1, .1, .02, 0, .14, .2, h).fertig());
    this.kopf = new THREE.Group(); this.kopf.position.set(0, .27, .2); this.kopf.add(new Bauer(0).box(.19, .16, .15, 0, 0, .04, f).box(.05, .07, .04, -.065, .15, .04, f).box(.05, .07, .04, .065, .15, .04, f).box(.1, .06, .03, 0, .01, .12, h).box(.025, .03, .012, -.05, .085, .117, "#1b2a1e").box(.025, .03, .012, .05, .085, .117, "#1b2a1e").box(.025, .018, .012, 0, .05, .137, "#c85a5a").fertig()); leib.add(this.kopf);
    this.beine = [[-.055, .14], [.055, .14], [-.055, -.14], [.055, -.14]].map(([x, z]) => { const b = new THREE.Group(); b.position.set(x, .15, z); b.add(new Bauer(0).box(.05, .15, .055, 0, -.15, 0, z > 0 ? h : f).fertig()); g.add(b); return b; });
    this.schwanz = new THREE.Group(); this.schwanz.position.set(0, .26, -.19); this.schwanz.add(new Bauer(0).box(.045, .045, .3, 0, -.02, -.14, f).box(.047, .047, .08, 0, -.021, -.27, "#b8652a").fertig()); leib.add(this.schwanz);
    this.ziel = 0; g.position.set(ORTE[6][0], 0, ORTE[6][1]); g.scale.setScalar(1.25); this.art = "schlaf"; this.bis = 14; this.blase = null; w.szene.add(g);
  }
  kopfPunkt() { return new THREE.Vector3(0, .6, 0).add(this.g.position); }
  miau() { this.blase = { text: ["Meow.", "Mrrrp?", "Ping!", "Prrrr …"][Math.random() * 4 | 0], bis: performance.now() + 1800 }; if (this.art === "schlaf") { this.art = "sitz"; this.bis = this.t + 5; } }
  tick(t, dt) {
    this.t = t; const g = this.g, S = Math.sin; let y = 0, rx = 0, ko = [0, S(t * .7) * .4, 0], bein = 0, sw = [.5, S(t * 1.6) * .5];
    if (this.art === "geht") { const [x, z] = ORTE[this.ziel], dx = x - g.position.x, dz = z - g.position.z, l = Math.hypot(dx, dz), s = dt * 1.5; if (l <= s) { g.position.set(x, 0, z); this.art = Math.random() < .55 ? "sitz" : "schlaf"; this.bis = t + (this.art === "schlaf" ? 45 + Math.random() * 60 : 8 + Math.random() * 14); } else { g.position.x += dx / l * s; g.position.z += dz / l * s; let w = Math.atan2(dx, dz) - g.rotation.y; w = Math.atan2(S(w), Math.cos(w)); g.rotation.y += w * Math.min(1, dt * 6); } bein = S(t * 13) * .6; sw = [1.1, S(t * 3) * .2]; ko = [0, 0, 0]; }
    else { if (t > this.bis) { let n; do n = Math.random() * ORTE.length | 0; while (n === this.ziel); this.ziel = n; this.art = "geht"; } if (this.art === "sitz") rx = -.55; else { y = -.1; ko = [.35, .7, 0]; sw = [.05, 1.3 + S(t * .6) * .1]; } }
    const k = Math.min(1, dt * 7), zu = (o, a, v) => { o[a] += (v - o[a]) * k; }; zu(this.leib.position, "y", y + S(t * 1.7) * .004); zu(this.leib.rotation, "x", rx); zu(this.kopf.rotation, "x", ko[0] - rx); zu(this.kopf.rotation, "y", ko[1]); zu(this.schwanz.rotation, "x", sw[0]); zu(this.schwanz.rotation, "y", sw[1]);
    this.beine.forEach((b, i) => { b.rotation.x = i % 3 ? -bein : bein; b.visible = this.art !== "schlaf" && !(this.art === "sitz" && i > 1); });
  }
}
