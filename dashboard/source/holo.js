import { THREE, Bauer, FARBE, misch } from "./basis.js";
const CYAN = "#58d6ff", ROT = "#ff4d42";
const holoMat = f => new THREE.MeshBasicMaterial({ color: f, vertexColors: true, transparent: true, opacity: .9, depthWrite: true });
/* Kleine Geräte aus Licht. Unterkante bei y = 0, etwa eine Einheit groß. */
const FORM = {
  router: b => b.box(1, .18, .7, 0, .1, 0, "#8fe6ff").box(.9, .04, .6, 0, .28, 0, "#2b7fa8").box(.05, .6, .05, -.4, .28, -.25, "#8fe6ff").box(.05, .6, .05, .4, .28, -.25, "#8fe6ff"),
  internet: b => { for (let i = 0; i < 90; i++) { const y = 1 - i / 89 * 2, r = Math.sqrt(1 - y * y), a = i * 2.39996; b.box(.075, .075, .075, Math.cos(a) * r * .62, .62 + y * .62, Math.sin(a) * r * .62, i % 5 ? "#3f9fd0" : "#c8f4ff"); } },
  pc: b => b.box(.42, .86, .8, -.3, 0, 0, "#3d8fb8").box(.03, .7, .6, -.07, .08, 0, "#c8f4ff").box(.72, .46, .05, .42, .34, .05, "#8fe6ff").box(.06, .3, .06, .42, .06, .05, "#3d8fb8").box(.36, .03, .24, .42, .03, .05, "#3d8fb8"),
  pi: b => { b.box(1.05, .07, .72, 0, .12, 0, "#2f9f7a").box(.24, .07, .24, -.12, .19, .02, "#c8f4ff"); for (const z of [-.22, 0, .22]) b.box(.24, .18, .18, .4, .19, z, "#8fe6ff"); b.box(.6, .05, .06, -.18, .19, -.28, "#ffe08a"); },
  panel: b => { b.box(1.15, .74, .05, 0, .2, 0, "#2b7fa8"); for (let i = 0; i < 6; i++) b.box(.32, .28, .03, -.35 + i % 3 * .35, .27 + (i / 3 | 0) * .32, .04, i % 2 ? "#8fe6ff" : "#c8f4ff"); },
  server: b => { for (let i = 0; i < 4; i++) b.box(.8, .18, .7, 0, .05 + i * .23, 0, "#3d8fb8").box(.7, .05, .02, 0, .11 + i * .23, .36, "#c8f4ff"); },
  kamera: b => b.box(.5, .36, .7, 0, .5, 0, "#8fe6ff").zyl(.14, .14, .2, 0, .58, .4, "#c8f4ff", { rx: Math.PI / 2 }).box(.08, .5, .08, 0, 0, -.1, "#3d8fb8"),
  drucker: b => b.box(1, .5, .7, 0, .1, 0, "#3d8fb8").box(.7, .3, .05, 0, .6, -.2, "#c8f4ff").box(.7, .03, .4, 0, .28, .4, "#c8f4ff"),
  licht: b => b.zyl(.3, .18, .45, 0, .5, 0, "#ffe9a8").zyl(.16, .16, .2, 0, .3, 0, "#8fe6ff").box(.05, .1, .05, 0, 0, 0, "#3d8fb8"),
  sensor: b => b.box(.7, .7, .1, 0, .1, 0, "#3d8fb8").zyl(.2, .2, .04, 0, .43, .07, "#c8f4ff", { rx: Math.PI / 2 }).box(.06, .3, .06, .25, .8, 0, "#8fe6ff"),
  geraet: b => b.box(.7, .5, .7, 0, .15, 0, "#3d8fb8").box(.72, .06, .72, 0, .42, 0, "#c8f4ff"),
};
/* Der Lagetisch: über ihm schwebt das Netz. Der Router steht in der Mitte, darüber das Internet, ringsum alle Geräte. */
export class Lagetisch {
  constructor(w) {
    const [x, , z] = w.tisch.pos; this.w = w; this.g = new THREE.Group(); this.g.position.set(x, 0, z); w.szene.add(this.g); this.knoten = {}; this.kennung = "";
    const b = new Bauer(0); b.zyl(.72, .92, .16, 0, 0, 0, "#1a2138", { n: 8 }).zyl(.5, .6, .5, 0, .16, 0, "#262f4d", { n: 8 }).zyl(1.42, 1.2, .16, 0, .66, 0, "#1a2138", { n: 16 }).zyl(1.3, 1.3, .03, 0, .82, 0, "#0a1020", { n: 32 });
    for (let i = 0; i < 32; i++) { const a = i / 32 * Math.PI * 2; b.box(.2, .025, .05, Math.sin(a) * 1.36, .825, Math.cos(a) * 1.36, "#2f86d8", { ry: a, art: "licht" }); if (i % 8 === 2) b.box(.5, .02, .26, Math.sin(a) * 1.62, .72, Math.cos(a) * 1.62, "#262f4d", { ry: a, rx: 0 }).box(.4, .012, .17, Math.sin(a) * 1.62, .741, Math.cos(a) * 1.62, "#2b7fa8", { ry: a, art: "licht" }); }
    this.g.add(b.fertig()); this.h = new THREE.Group(); this.h.position.y = .86; this.g.add(this.h); this.ring = new THREE.Group(); this.h.add(this.ring);
    this.kegelU = { t: { value: 0 } }; const kegel = new THREE.Mesh(new THREE.CylinderGeometry(1.66, 1.18, 2.9, 48, 1, true), new THREE.ShaderMaterial({ uniforms: this.kegelU, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: "varying vec2 v; void main(){ v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }", fragmentShader: "varying vec2 v; uniform float t; void main(){ float a = pow(1. - v.y, 2.6) * .13 + .008; a *= .8 + .2 * sin(v.y * 90. - t * 3.); a += smoothstep(.02, 0., abs(v.y - fract(t * .13))) * .1 * (1. - v.y); gl_FragColor = vec4(vec3(.22, .72, 1.) * a, 1.); }" })); kegel.position.y = 1.45; this.h.add(kegel);
    for (const [r1, r2, o] of [[1.13, 1.16, .5], [.92, .935, .4], [.5, .515, .4]]) { const m = new THREE.Mesh(new THREE.RingGeometry(r1, r2, 56).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: CYAN, transparent: true, opacity: o, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); m.position.y = .02; this.h.add(m); }
    this.licht = new THREE.PointLight("#4fb8ff", 5, 6, 1.4); this.licht.position.set(0, 1.9, 0); this.g.add(this.licht);
  }
  setzen(systeme) {
    const ident = systeme.map(s => s.id + s.art).join(); if (ident !== this.kennung) this.bauen(systeme, ident);
    for (const s of systeme) { const k = this.knoten[s.id]; if (!k) continue; k.an = s.online; k.ruht = !!s.pausiert; const ms = s.dienste.length ? Math.min(...s.dienste.map(d => d.ms || 400)) : 5; k.takt = .9 + Math.min(300, ms) / 160; }
  }
  bauen(systeme, ident) {
    this.kennung = ident; for (const id in this.knoten) { const k = this.knoten[id]; k.g.removeFromParent(); k.linie && k.linie.removeFromParent(); k.puls && k.puls.removeFromParent(); } this.knoten = {};
    const mitte = systeme.find(s => s.art === "router"), netz = systeme.find(s => s.art === "internet"), rest = systeme.filter(s => s !== mitte && s !== netz), m0 = new THREE.Vector3(0, 1.06, 0);
    const setze = (s, p, gr, ring, von) => { const b = new Bauer(0); (FORM[s.art] || FORM.geraet)(b); const g = b.fertig(false), mat = holoMat(CYAN); g.children.forEach(m => { m.material = mat; m.renderOrder = 4; }); g.scale.setScalar(gr); g.position.copy(p); (ring ? this.ring : this.h).add(g); const k = this.knoten[s.id] = { id: s.id, g, mat, p: p.clone(), gr, ring, an: s.online, takt: 1.4, blitz: 0, phase: Object.keys(this.knoten).length * 1.3 };
      if (von) { const z = p.clone(); z.y += gr * .35; const l = z.distanceTo(von), lm = new THREE.Mesh(new THREE.BoxGeometry(.018, .018, l), new THREE.MeshBasicMaterial({ color: CYAN, transparent: true, opacity: .55, blending: THREE.AdditiveBlending, depthWrite: false })); lm.position.copy(von).add(z).multiplyScalar(.5); lm.lookAt(0, 0, 0); const r = z.clone().sub(von).normalize(); lm.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), r); const pu = new THREE.Mesh(new THREE.BoxGeometry(.055, .055, .055), new THREE.MeshBasicMaterial({ color: "#e8fbff" })); pu.material.color.multiplyScalar(2.4); for (const o of [lm, pu]) (ring ? this.ring : this.h).add(o); Object.assign(k, { linie: lm, puls: pu, von, zu: z }); } };
    if (mitte) setze(mitte, new THREE.Vector3(0, .92, 0), .56, false); if (netz) setze(netz, new THREE.Vector3(0, 1.86, 0), .62, false, mitte ? m0 : null);
    // Ein Ring fasst acht Geräte, danach kommt außen und tiefer der nächste
    rest.forEach((s, i) => { const reihe = i >> 3, n = Math.min(8, rest.length - reihe * 8), a = (i % 8) / n * Math.PI * 2 + reihe * .4, r = 1.02 + reihe * .34; setze(s, new THREE.Vector3(Math.sin(a) * r, .42 - reihe * .16, Math.cos(a) * r), rest.length > 8 ? .38 : .58, true, m0); });
  }
  punkt(id) { const k = this.knoten[id]; if (!k) return null; return k.g.localToWorld(new THREE.Vector3(0, -.12, 0)); }
  blitz(id) { const k = this.knoten[id]; if (k) k.blitz = 1; }
  tick(t, dt) {
    this.kegelU.t.value = t; this.ring.rotation.y = t * .11;
    for (const id in this.knoten) { const k = this.knoten[id], tot = k.an === false; k.blitz = Math.max(0, k.blitz - dt * 1.1); k.g.rotation.y = (k.ring ? -this.ring.rotation.y : 0) + (id === "internet" ? t * .35 : .55); k.g.scale.setScalar(k.gr * (1 + k.blitz * .35)); const hell = tot ? (Math.sin(t * 9) > -.3 ? 1.1 : .25) : 1.02 + k.blitz * 1.9 + Math.sin(t * 2 + k.phase) * .07; if (k.ruht) k.mat.color.setScalar(.22); else if (tot) k.mat.color.setRGB(1.7 * hell, .22 * hell, .18 * hell); else k.mat.color.setScalar(hell);
      if (k.linie) { k.linie.material.color.set(tot ? ROT : CYAN); k.linie.material.opacity = k.ruht ? .08 : tot ? .22 : .5 + k.blitz * .5; const u = ((t + k.phase) / k.takt) % 2, v = u < 1 ? u : 2 - u; k.puls.visible = !tot && !k.ruht; k.puls.position.lerpVectors(k.von, k.zu, v); } }
  }
}
/* Lichtleitungen im Boden, von jedem Schreibtisch zum Lagetisch. Echte Aktionen laufen als Impuls hindurch. */
export class Leitungen {
  constructor(w, ids, tisch) {
    this.w = w; this.tisch = tisch; this.bahn = {}; this.pakete = []; this.geo = new THREE.BoxGeometry(1, .05, .1); const [tx, , tz] = w.tisch.pos;
    ids.forEach((id, i) => { const v = (i - (ids.length - 1) / 2) * .1, a = w.plaetze[id], roh = w.weg({ ...a, raus: null }, { ...w.tisch, pos: [tx + v * 1.5, 0, tz + 1.3], bahn: 1.75 }).slice(0, -1), oben = a.pos[2] < 0 && a.raum !== "halle"; const q = [[a.pos[0], a.pos[2] + .9]]; for (const [x, , z] of roh) q.push([x + v, z + (Math.abs(z - 1.75) < .01 || Math.abs(z + 2.3) < .01 ? v : 0)]);
      // Nur gerade Stücke: erst quer, dann längs. Von hinten geht es direkt an die Rückseite des Tisches.
      const p = [q[0]]; for (let k = 1; k < q.length; k++) { const [x0, z0] = p[p.length - 1], [x1, z1] = q[k]; if (Math.abs(x1 - x0) > .02 && Math.abs(z1 - z0) > .02) p.push([x1, z0]); p.push([x1, z1]); } const ende = oben ? [tx + v * 1.5, tz - 1.35] : [tx + v * 1.5, tz + 1.35]; let k = p.findIndex(([, z]) => oben ? Math.abs(z - (-2.3 + v)) < .01 : Math.abs(z - (1.75 + v)) < .01); if (k > 0) p.length = k + 1; p.push([ende[0], p[p.length - 1][1]], ende);
      const b = new Bauer(0); for (let k = 1; k < p.length; k++) { const [x0, z0] = p[k - 1], [x1, z1] = p[k], l = Math.hypot(x1 - x0, z1 - z0); if (l > .02) b.box(Math.abs(x1 - x0) + .045, .008, Math.abs(z1 - z0) + .045, (x0 + x1) / 2, .031, (z0 + z1) / 2, "#ffffff"); } const g = b.fertig(false), mat = new THREE.MeshBasicMaterial({ color: FARBE[id] }); g.children.forEach(m => { m.material = mat; }); w.szene.add(g); this.bahn[id] = { p: p.map(([x, z]) => new THREE.Vector3(x, .06, z)), mat, f: new THREE.Color(FARBE[id]), hell: .2 }; });
  }
  /* von/nach: Agent oder null für den Tisch. knoten: Gerät, das am Ende aufleuchtet. */
  impuls(von, nach, knoten) { const a = von && this.bahn[von], b = nach && this.bahn[nach]; if (!a && !b) return; if (this.pakete.length > 26) return; const f = (a || b).f, p = [...(a ? a.p : []), ...(b ? [...b.p].reverse() : [])], m = new THREE.Mesh(this.geo, new THREE.MeshBasicMaterial({ color: f.clone().lerp(new THREE.Color("#fff"), .35).multiplyScalar(3.2) })); this.w.szene.add(m); this.pakete.push({ m, p, i: 0, s: 0, knoten, tischBei: a ? a.p.length - 1 : 0, an: [a, b] }); }
  tick(dt, aktiv) {
    for (const id in this.bahn) { const b = this.bahn[id], z = aktiv[id] ? .85 : .16; b.hell += (z - b.hell) * Math.min(1, dt * 2.5); b.mat.color.copy(b.f).multiplyScalar(b.hell); }
    for (let n = this.pakete.length - 1; n >= 0; n--) { const q = this.pakete[n]; let weg = dt * 11; while (weg > 0 && q.i < q.p.length - 1) { const l = q.p[q.i].distanceTo(q.p[q.i + 1]); if (q.s + weg < l) { q.s += weg; weg = 0; } else { weg -= l - q.s; q.s = 0; q.i++; if (q.i === q.tischBei && q.knoten) this.tisch.blitz(q.knoten); } } if (q.i >= q.p.length - 1) { q.m.removeFromParent(); q.m.material.dispose(); this.pakete.splice(n, 1); continue; } const a = q.p[q.i], b = q.p[q.i + 1], d = b.clone().sub(a), l = d.length() || 1; q.m.position.copy(a).addScaledVector(d, q.s / l); q.m.rotation.y = Math.abs(d.x) > Math.abs(d.z) ? 0 : Math.PI / 2; q.m.scale.x = .55; for (const b of q.an) if (b) b.hell = Math.max(b.hell, .8); }
  }
}
