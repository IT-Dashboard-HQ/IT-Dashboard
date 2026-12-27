import { THREE } from "./basis.js";
/* Laufnetz: tastet die Möbel eines Raums ab und findet Wege dazwischen. So kann die Figur frei herumlaufen, ohne durch Wände zu gehen. */
export class Gitter {
  constructor(szene, [x0, x1, z0, z1], draussen = null, radius = .3, s = .2) {
    Object.assign(this, { x0, z0, s, nx: Math.round((x1 - x0) / s), nz: Math.round((z1 - z0) / s) }); const roh = new Uint8Array(this.nx * this.nz), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(); szene.updateMatrixWorld(true);
    szene.traverse(o => {
      if (!o.isMesh || o.isInstancedMesh || o.userData.durchlaessig || o.material.blending === THREE.AdditiveBlending) return; for (let e = o; e; e = e.parent) if (e.userData.durchlaessig) return;
      const p = o.geometry.attributes.position, ix = o.geometry.index, n = ix ? ix.count : p.count; if (!p || n > 9e5) return;
      for (let i = 0; i < n; i += 3) {
        a.fromBufferAttribute(p, ix ? ix.getX(i) : i).applyMatrix4(o.matrixWorld); b.fromBufferAttribute(p, ix ? ix.getX(i + 1) : i + 1).applyMatrix4(o.matrixWorld); c.fromBufferAttribute(p, ix ? ix.getX(i + 2) : i + 2).applyMatrix4(o.matrixWorld);
        if (Math.max(a.y, b.y, c.y) < .2 || Math.min(a.y, b.y, c.y) > 1.7) continue; // Teppiche und Decke stören nicht
        const i0 = Math.max(0, Math.floor((Math.min(a.x, b.x, c.x) - x0) / s)), i1 = Math.min(this.nx - 1, Math.floor((Math.max(a.x, b.x, c.x) - x0) / s)), j0 = Math.max(0, Math.floor((Math.min(a.z, b.z, c.z) - z0) / s)), j1 = Math.min(this.nz - 1, Math.floor((Math.max(a.z, b.z, c.z) - z0) / s));
        for (let j = j0; j <= j1; j++) for (let k = i0; k <= i1; k++) if (!roh[j * this.nx + k] && nah(x0 + (k + .5) * s, z0 + (j + .5) * s, a, b, c) < s * .72) roh[j * this.nx + k] = 1;
      }
    });
    const netz = radius => { const zu = new Uint8Array(roh.length), r = Math.ceil(radius / s); for (let j = 0; j < this.nz; j++) for (let i = 0; i < this.nx; i++) { let t = i < 2 || j < 2 || i > this.nx - 3 || j > this.nz - 3 || !!draussen && draussen(x0 + (i + .5) * s, z0 + (j + .5) * s); for (let dj = -r; dj <= r && !t; dj++) for (let di = -r; di <= r && !t; di++) { const u = i + di, v = j + dj; if (u >= 0 && v >= 0 && u < this.nx && v < this.nz && roh[v * this.nx + u] && Math.hypot(di, dj) * s < radius + s * .3) t = true; } zu[j * this.nx + i] = t ? 1 : 0; } return zu; }; this.zu = netz(radius); this.eng = netz(.1);
  }
  zelle(x, z) { return [Math.floor((x - this.x0) / this.s), Math.floor((z - this.z0) / this.s)]; }
  frei(x, z) { const [i, j] = this.zelle(x, z); return i >= 0 && j >= 0 && i < this.nx && j < this.nz && !this.zu[j * this.nx + i]; }
  naechste(x, z) { const [ci, cj] = this.zelle(x, z); let b = null, d = 1e9; for (let r = 0; r < 14; r++) { for (let j = cj - r; j <= cj + r; j++) for (let i = ci - r; i <= ci + r; i++) { if (Math.max(Math.abs(i - ci), Math.abs(j - cj)) !== r || i < 0 || j < 0 || i >= this.nx || j >= this.nz || this.zu[j * this.nx + i]) continue; const l = Math.hypot(i - ci, j - cj); if (l < d) { d = l; b = [i, j]; } } if (b) return b; } return null; }
  sicht(a, b) { const [x0, z0] = a, [x1, z1] = b, n = Math.ceil(Math.hypot(x1 - x0, z1 - z0) / (this.s * .5)); for (let k = 1; k < n; k++) if (!this.frei(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n)) return false; return true; }
  /* Kürzester Weg als Liste von [x, z], ohne Start. Ziel darf auf einem Möbel liegen: dann endet das Laufnetz daneben. */
  weg(von, nach) { // in engen Ecken hilft ein Netz mit weniger Abstand. Geht auch das nicht, endet der Weg so nah wie möglich und nie quer durch eine Wand
    const w = this.suche(von, nach); if (w) return w; const weit = this.zu; this.zu = this.eng; try { return this.suche(von, nach) || this.suche(von, nach, true) || this.bleib(von); } finally { this.zu = weit; }
  }
  bleib(von) { const w = [von]; w.davor = true; return w; } // kein Weg: stehen bleiben
  suche(von, nach, nah) {
    const A = this.naechste(...von), Z = this.naechste(...nach); if (!A || !Z) return nah ? this.bleib(von) : null; const N = this.nx, id = (i, j) => j * N + i, start = id(...A), g = new Float32Array(this.nx * this.nz).fill(1e9), her = new Int32Array(g.length).fill(-1), eimer = [[]]; let ziel = id(...Z); g[start] = 0; const h = k => Math.hypot(k % N - Z[0], (k / N | 0) - Z[1]), rein = k => { const e = (g[k] + h(k)) * 2 | 0; (eimer[e] = eimer[e] || []).push(k); }; rein(start);
    for (let e = 0; e < eimer.length && her[ziel] < 0; e++) for (let n = 0; eimer[e] && n < eimer[e].length; n++) { const k = eimer[e][n], i = k % N, j = k / N | 0; if (k === ziel) break; for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) { if (!di && !dj) continue; const u = i + di, v = j + dj; if (u < 0 || v < 0 || u >= N || v >= this.nz) continue; const m = id(u, v); if (this.zu[m] || di && dj && (this.zu[id(u, j)] || this.zu[id(i, v)])) continue; const q = g[k] + (di && dj ? 1.414 : 1); if (q < g[m] - 1e-4) { g[m] = q; her[m] = k; rein(m); } } }
    if (her[ziel] < 0 && start !== ziel) { if (!nah) return null; let b = 1e9; for (let k = 0; k < g.length; k++) if (g[k] < 1e8 && h(k) < b) { b = h(k); ziel = k; } } const p = []; for (let k = ziel; k >= 0 && k !== start; k = her[k]) p.push([this.x0 + (k % N + .5) * this.s, this.z0 + ((k / N | 0) + .5) * this.s]); p.reverse();
    const kurz = []; let jetzt = this.frei(...von) ? von : [this.x0 + (A[0] + .5) * this.s, this.z0 + (A[1] + .5) * this.s]; if (!this.frei(...von)) kurz.push(jetzt); for (let k = 0; k < p.length;) { let m = p.length - 1; while (m > k && !this.sicht(jetzt, p[m])) m--; kurz.push(p[m]); jetzt = p[m]; k = m + 1; } if (nah) { if (!kurz.length) return this.bleib(von); kurz.davor = true; } else kurz.push(nach); return kurz;
  }
}
function nah(px, pz, a, b, c) { // Abstand eines Punkts zum Dreieck, von oben gesehen
  const s = (u, v) => (v.x - u.x) * (pz - u.z) - (v.z - u.z) * (px - u.x), p = s(a, b), q = s(b, c), r = s(c, a); if (p >= 0 && q >= 0 && r >= 0 && p + q + r > 1e-6 || p <= 0 && q <= 0 && r <= 0 && p + q + r < -1e-6) return 0;
  const k = (u, v) => { const x = v.x - u.x, z = v.z - u.z, l = x * x + z * z, t = l ? Math.max(0, Math.min(1, ((px - u.x) * x + (pz - u.z) * z) / l)) : 0; return Math.hypot(px - u.x - t * x, pz - u.z - t * z); }; return Math.min(k(a, b), k(b, c), k(c, a));
}
