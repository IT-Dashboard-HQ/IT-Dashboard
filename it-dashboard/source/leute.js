import { THREE, FARBE, NAME } from "./basis.js"; import { figur, pose } from "./figuren3d.js";
/* Ein Mensch in der Welt: sitzt, geht, redet. Wege sind Listen von Punkten [x, y, z]. */
export class Mensch {
  constructor(id, welt, stil, satz) { this.id = id; this.welt = welt; this.f = figur(id, stil, satz); this.platz = welt.plaetze[id]; this.pfad = []; this.wartet = []; this.zeit = 0; this.blase = null; this.aktiv = true; this.beschaeftigt = false; this.setzen(this.platz); welt.szene.add(this.f); }
  get name() { return NAME[this.id]; }
  setzen(p) { this.f.position.set(...p.pos); this.f.rotation.y = this.blick = p.ry; this.haltung = p.haltung; this.ort = p; }
  gehe(ziel) { const f = this.f.position, o = this.ort.pos, von = this.pfad.length || Math.hypot(f.x - o[0], f.z - o[2]) > .3 ? { pos: [f.x, f.y, f.z] } : this.ort; /* wer unterwegs umkehrt, startet da, wo er gerade ist, sonst liefe er quer durch die Wand */ this.pfad = this.welt.weg(von, ziel).map(p => new THREE.Vector3(...p)); this.haltung = "gehen"; this.ort = ziel; return new Promise(r => { this.fertig = r; }); }
  dreheZu(m) { const d = m.f.position.clone().sub(this.f.position); this.blick = Math.atan2(d.x, d.z); }
  sagt(text, dauer = 3400, zusatz = null) { this.blase = { text, bis: performance.now() + dauer, ...zusatz }; return new Promise(r => setTimeout(r, dauer)); }
  kopfPunkt() { return new THREE.Vector3(0, (["sofa", "lachensofa"].includes(this.haltung) ? 1.5 : ["tippen", "sitzen"].includes(this.haltung) ? 1.62 : 1.98) * this.welt.massstab, 0).add(this.f.position); }
  tick(t, dt) {
    if (this.pfad.length) {
      const z = this.pfad[0], d = z.clone().sub(this.f.position), l = d.length(), s = dt * (Math.abs(d.y) > .3 && Math.hypot(d.x, d.z) < .1 ? 3.6 : 2.6) * this.welt.massstab * (this.tempo || 1);
      if (Math.hypot(d.x, d.z) > .05) this.blick = Math.atan2(d.x, d.z);
      this.imLift = Math.abs(d.y) > .3 && Math.hypot(d.x, d.z) < .1;
      if (l <= s) { this.f.position.copy(z); this.pfad.shift(); if (!this.pfad.length) { const p = this.f.position, o = this.ort.pos; this.haltung = Math.hypot(p.x - o[0], p.z - o[2]) > .3 ? "stehen" : this.ort.haltung; this.blick = this.ort.ry; const r = this.fertig; this.fertig = null; r && r(); } } else this.f.position.addScaledVector(d, s / l);
    }
    let w = this.blick - this.f.rotation.y; w = Math.atan2(Math.sin(w), Math.cos(w)); this.f.rotation.y += w * Math.min(1, dt * 9);
    pose(this.f, this.imLift && this.pfad.length ? "hoeren" : this.haltung, t);
  }
}
