import { THREE, Bauer, FARBE, IDS } from "./basis.js";

/* Festtage: Mützen vom 24.12. bis 1.1., zu Silvester Feuerwerk vor den Fenstern. Reine Optik, liest nur die Uhr.
   Vorschau ohne Warten: ?fest=muetzen oder ?fest=silvester an die Adresse hängen (Mitternacht kommt nach rund 30 Sekunden). */
const VORSCHAU = new URLSearchParams(location.search).get("fest"), AB = performance.now();
export const probezeit = () => VORSCHAU === "silvester" ? new Date(new Date(2026, 11, 31, 23, 59, 25).getTime() + performance.now() - AB) : VORSCHAU === "muetzen" ? new Date(2026, 11, 27, new Date().getHours(), new Date().getMinutes()) : null;
export const FEST = {
  an: true, muetzen: false, feuer: 0,
  /* Gibt true zurück, wenn gerade das neue Jahr beginnt und die Seite dabei offen ist. */
  stellen(d) {
    const M = d.getMonth(), T = d.getDate(), min = d.getHours() * 60 + d.getMinutes(), silvester = M === 11 && T === 31, neujahr = M === 0 && T === 1, vorher = this.abend;
    this.muetzen = M === 11 && T > 23 || neujahr; this.abend = silvester && min > 1430;
    this.feuer = silvester && min >= 1080 ? 1 : neujahr && min < 25 ? 9 : neujahr && min < 60 ? 2 : 0;
    return !!vorher && neujahr;
  },
};
const FARBEN = [...IDS.map(k => FARBE[k]), "#ffffff"], zufall = n => { const v = Math.sin(n * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
/* Raketen in ein Fensterbild malen: steigen auf, platzen, fallen. Rechnet nur aus der Zeit, merkt sich nichts. */
export function feuerwerk(x, t, w, oben, unten, gross) {
  if (!FEST.an || !FEST.feuer) return;
  for (let i = 0; i < FEST.feuer; i++) {
    const P = FEST.feuer > 1 ? 2.5 + i * .23 : 13, s = t + i * .83, k = Math.floor(s / P), u = s - k * P, n = i * 31 + k * 7.3, px = Math.round(w * (.06 + .88 * zufall(n))), py = Math.round(oben + (unten - oben) * zufall(n + 1.7)), f = FARBEN[Math.floor(zufall(n + 3.1) * FARBEN.length)];
    if (u < .55) { x.fillStyle = "#ffe9b0"; x.fillRect(px, Math.round(py + (1 - u / .55) * (unten + gross * 1.4 - py)), 1, 3); }
    else if (u < 2.4) { const v = (u - .55) / 1.85, r = gross * (.75 + .5 * zufall(n + 5)) * (1 - (1 - v) ** 3), z = 16;
      x.fillStyle = f; x.globalAlpha = .16 * (1 - v); for (let j = -r | 0; j <= r; j += 2) { const b = Math.sqrt(Math.max(0, r * r - j * j)); x.fillRect(Math.round(px - b), py + j, Math.round(b * 2), 2); }
      x.globalAlpha = Math.min(1, (1 - v) * 2.2);
      for (let j = 0; j < z * 3; j++) { const a = j / z * Math.PI * 2 / 3 + k, q = r * [1, .72, .4][j % 3]; x.fillStyle = j % 4 ? f : "#ffffff"; x.fillRect(Math.round(px + Math.cos(a) * q), Math.round(py + Math.sin(a) * q + v * v * gross * .4), gross > 25 ? 3 : 2, gross > 25 ? 3 : 2); }
      x.globalAlpha = 1; }
  }
}
/* Dasselbe über dem Dach, als kleine Würfel. Nur rund um Mitternacht. */
export class Dachfeuer {
  constructor(szene, [x0, x1], [y0, y1], [z0, z1], art = 1) {
    this.kasten = [x0, x1, y0, y1, z0, z1]; this.art = art; this.n = 8; this.je = 42; this.t = new THREE.Object3D(); this.f = new THREE.Color();
    this.m = new THREE.InstancedMesh(new THREE.BoxGeometry(.17, .17, .17), new THREE.MeshBasicMaterial(), this.n * this.je); this.m.frustumCulled = false; this.m.visible = false; this.m.setColorAt(0, this.f); szene.add(this.m);
  }
  tick(t) {
    const an = FEST.an && FEST.feuer > 1; this.m.visible = an; if (!an) return;
    const [x0, x1, y0, y1, z0, z1] = this.kasten, zahl = FEST.feuer > 4 ? this.n : 2, o = this.t;
    for (let i = 0, q = 0; i < this.n; i++) {
      const P = 2.7 + i * .21, s = t + i * .71, k = Math.floor(s / P), u = s - k * P, n = this.art * 97 + i * 17 + k * 5.7, X = x0 + (x1 - x0) * zufall(n), Y = y0 + (y1 - y0) * zufall(n + 1.3), Z = z0 + (z1 - z0) * zufall(n + 2.9), R = 1.5 + 1.1 * zufall(n + 4.1), v = (u - .7) / 1.9; this.f.set(FARBEN[Math.floor(zufall(n + 6.3) * FARBEN.length)]).multiplyScalar(1.25);
      for (let j = 0; j < this.je; j++, q++) {
        if (i >= zahl || v > 1) o.scale.setScalar(0);
        else if (v < 0) { o.position.set(X, Y * Math.max(0, u / .7) - j * .16, Z); o.scale.setScalar(j < 5 ? .8 - j * .14 : 0); }
        else { const a = j * 2.39996, h = 1 - 2 * (j + .5) / this.je, b = Math.sqrt(1 - h * h), w = R * (1 - (1 - v) ** 3); o.position.set(X + Math.cos(a) * b * w, Y + h * w - v * v * 1.1, Z + Math.sin(a) * b * w); o.scale.setScalar(1.15 * (1 - v ** 3)); }
        o.updateMatrix(); this.m.setMatrixAt(q, o.matrix); this.m.setColorAt(q, this.f);
      }
    }
    this.m.instanceMatrix.needsUpdate = this.m.instanceColor.needsUpdate = true;
  }
}
export function muetze() {
  const h = new Bauer(0).box(.36, .07, .34, 0, .3, 0, "#f4f1ea").box(.3, .12, .28, 0, .36, 0, "#c2303c").box(.22, .1, .2, .03, .47, -.02, "#c2303c").box(.12, .09, .12, .09, .55, -.04, "#c2303c").box(.09, .09, .09, .17, .55, -.05, "#f4f1ea").fertig(false);
  h.name = "muetze"; return h;
}
export const PROSIT = { leiter: "Happy New Year, boss!", security: "Cheers! No incidents so far this year.", compliance: "Happy New Year. No conditions attached.", docs: "0:00, new year. It's been recorded.", network: "Cheers! The connection to the new year is up.", cloud: "New year, still no access.", onprem: "Cheers! The server keeps running.", pc: "Cheers! Please don't restart now." };
