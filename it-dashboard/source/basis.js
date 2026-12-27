import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

export const FARBE = { leiter: "#ff5d8f", security: "#ff7a45", compliance: "#9d83ff", network: "#3fa9ff", cloud: "#2fd3dd", onprem: "#4fdc8c", docs: "#ffc145", pc: "#c3e04f" };
export const NAME = { leiter: "Head of IT", security: "Security", compliance: "Compliance", network: "Network", cloud: "Cloud", onprem: "On-prem", docs: "Documentation", pc: "PC" };
export const IDS = Object.keys(FARBE); // Stammplätze. Wer sonst noch in Hermes angelegt ist, bekommt einen Platz im neuen Raum (neueKollegen in buero.js)

/* Beleuchtete Flächen laufen sanft gegen eine Obergrenze. So wird nichts überbelichtet, und nachleuchten dürfen nur echte Lichter (art "licht"). */
const GRENZE = "float hell = max(max(outgoingLight.r, outgoingLight.g), outgoingLight.b); if (hell > .45) outgoingLight *= (.45 + .3 * (1. - exp((.45 - hell) / .3))) / hell;";
export const matt = o => { const m = new THREE.MeshLambertMaterial(o); m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace("#include <opaque_fragment>", GRENZE + "\n#include <opaque_fragment>"); }; m.customProgramCacheKey = () => "grenze"; return m; };
const MATT = matt({ vertexColors: true });
const LICHT = new THREE.MeshBasicMaterial({ vertexColors: true }); LICHT.color.setScalar(1.6); // heller als Weiß: nur das leuchtet nach
const GLAS = new THREE.MeshLambertMaterial({ vertexColors: true, transparent: true, opacity: 0.16, depthWrite: false });
const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), eu = new THREE.Euler(), c = new THREE.Color();

/* Sammelt Körper und verschmilzt sie. y ist immer die Unterkante, x und z die Mitte. */
export class Bauer {
  constructor(rund = 0) { this.t = { matt: [], licht: [], glas: [] }; this.rund = rund; }
  geo(g, x, y, z, f, o) {
    g = g.index ? g.toNonIndexed() : g; g.deleteAttribute("uv");
    q.setFromEuler(eu.set(o.rx || 0, o.ry || 0, o.rz || 0)); g.applyMatrix4(m4.compose(new THREE.Vector3(x, y, z), q, new THREE.Vector3(1, 1, 1)));
    c.set(f); const n = g.attributes.position.count, a = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { a[i * 3] = c.r; a[i * 3 + 1] = c.g; a[i * 3 + 2] = c.b; }
    g.setAttribute("color", new THREE.BufferAttribute(a, 3)); this.t[o.art || "matt"].push(g); return this;
  }
  box(w, h, d, x, y, z, f, o = {}) {
    const r = o.r !== undefined ? o.r : this.rund, k = Math.min(w, h, d);
    const g = r > 0 && k > 0.028 ? new RoundedBoxGeometry(w, h, d, 3, k * Math.min(0.49, r)) : new THREE.BoxGeometry(w, h, d);
    return this.geo(g, x, y + h / 2, z, f, o);
  }
  zyl(r1, r2, h, x, y, z, f, o = {}) { return this.geo(new THREE.CylinderGeometry(r1, r2, h, o.n || 14), x, y + h / 2, z, f, o); }
  ring(r, d, x, y, z, f, o = {}) { return this.geo(new THREE.TorusGeometry(r, d, this.rund ? 8 : 4, o.n || (this.rund ? 22 : 10)), x, y, z, f, o); }
  kugel(r, x, y, z, f, o = {}) { return this.geo(this.rund ? new THREE.SphereGeometry(r, 16, 12) : new THREE.BoxGeometry(r * 1.7, r * 1.7, r * 1.7), x, y, z, f, o); }
  fertig(schatten = true) {
    const g = new THREE.Group();
    for (const [art, mat] of [["matt", MATT], ["licht", LICHT], ["glas", GLAS]]) if (this.t[art].length) {
      const mesh = new THREE.Mesh(mergeGeometries(this.t[art]), mat);
      if (schatten && art === "matt") mesh.castShadow = mesh.receiveShadow = true;
      if (art === "glas") mesh.renderOrder = 2;
      g.add(mesh);
    }
    return g;
  }
}
export const misch = (a, b, t) => "#" + new THREE.Color(a).lerp(new THREE.Color(b), t).getHexString();
let saat = 11; export const zufall = () => (saat = (saat * 16807) % 2147483647) / 2147483647;
export { THREE };
