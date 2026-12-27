import { THREE, Bauer, IDS, FARBE } from "./basis.js"; import { figur, pose } from "./figuren3d.js";
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(1800, 520); r.shadowMap.enabled = true; document.body.style.margin = 0; document.body.append(r.domElement);
const s = new THREE.Scene(); s.background = new THREE.Color("#2a3145"); s.add(new THREE.HemisphereLight("#dfe8ff", "#4a4358", 1.9)); const l = new THREE.DirectionalLight("#fff3e0", 2.6); l.position.set(4, 8, 7); l.castShadow = true; l.shadow.mapSize.set(2048, 2048); Object.assign(l.shadow.camera, { left: -8, right: 8, top: 4, bottom: -2 }); s.add(l);
const stil = new URLSearchParams(location.search).get("stil") || "voxel", dreh = +(new URLSearchParams(location.search).get("d") || .35);
s.add(new Bauer().box(20, .1, 4, 0, -.1, 0, "#39425c").fertig());
IDS.forEach((id, i) => { const f = figur(id, stil, new URLSearchParams(location.search).get("satz") || "A"); f.position.x = (i - 3) * 1.28; f.rotation.y = dreh; for (let k = 0; k < 40; k++) pose(f, "stolz", 1); s.add(f); });
const c = new THREE.PerspectiveCamera(20, 1800 / 520, .1, 60); c.position.set(0, 1.5, 7.6); c.lookAt(0, .98, 0); r.render(s, c); document.title = "ok";
