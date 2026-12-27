import { THREE } from "./basis.js";
import { RenderPixelatedPass } from "three/examples/jsm/postprocessing/RenderPixelatedPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { FullScreenQuad } from "three/examples/jsm/postprocessing/Pass.js";
const HALB = f => ({ type: THREE.HalfFloatType, minFilter: f, magFilter: f });
/* Ein Bild entsteht in kleinen Pixeln: Szene, Spiegelung im Boden, Kanten, Leuchten, dann hart vergrößert.
   Es gibt zwei Räume. Die Videowand im Chefbüro zeigt die Abteilung live über eine eigene Kamera. */
export class PixelBild {
  constructor(r, kam) {
    Object.assign(this, { r, kam, px: 2, schoen: true, n: 0, raum: null });
    this.farbe = new THREE.WebGLRenderTarget(4, 4, { ...HALB(THREE.NearestFilter), depthTexture: new THREE.DepthTexture(4, 4) }); this.normal = new THREE.WebGLRenderTarget(4, 4, HALB(THREE.NearestFilter)); this.fertig = new THREE.WebGLRenderTarget(4, 4, HALB(THREE.NearestFilter)); this.spiegel = new THREE.WebGLRenderTarget(4, 4, HALB(THREE.LinearFilter));
    this.live = new THREE.WebGLRenderTarget(384, 216, HALB(THREE.NearestFilter)); this.liveKam = new THREE.PerspectiveCamera(36, 16 / 9, 1, 90);
    this.kanten = new RenderPixelatedPass(2, new THREE.Scene(), kam).pixelatedMaterial; this.quad = new FullScreenQuad(this.kanten); this.normalen = new THREE.MeshNormalMaterial(); this.bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), .36, .5, 1.4);
    this.sk = new THREE.OrthographicCamera(); this.sk.matrixAutoUpdate = this.sk.matrixWorldAutoUpdate = false; this.S = new THREE.Matrix4().makeScale(1, -1, 1); this.F = new THREE.Matrix4().makeScale(-1, 1, 1); this.schnitt = [new THREE.Plane(new THREE.Vector3(0, 1, 0), -.06)];
    this.u = { bild: { value: this.spiegel.texture }, aufl: { value: new THREE.Vector2(1, 1) } };
    // Raumwechsel: das Bild wird grob und zieht sich zu einem Kreis zusammen
    this.aus = new OutputPass(); this.aus.renderToScreen = true; const m = this.aus.material; this.w = { wAufl: { value: new THREE.Vector2(1, 1) }, wMitte: { value: new THREE.Vector2() }, wRadius: { value: 1e5 }, wKorn: { value: 1 } }; Object.assign(m.uniforms, this.w);
    m.fragmentShader = m.fragmentShader.replace("varying vec2 vUv;", "varying vec2 vUv; uniform vec2 wAufl, wMitte; uniform float wRadius, wKorn;").replace("texture2D( tDiffuse, vUv )", "texture2D( tDiffuse, wKorn > 1.5 ? (floor(vUv * wAufl / wKorn) + .5) * wKorn / wAufl : vUv )").replace(/\}\s*$/, "vec2 wq = (floor(vUv * wAufl / 12.) + .5) * 12.; float wd = distance(wq, wMitte); if (wd > wRadius) gl_FragColor = vec4(.03, .04, .09, 1.); else if (wd > wRadius - 14.) gl_FragColor = vec4(1., .82, .45, 1.);\n}");
    r.shadowMap.autoUpdate = false;
  }
  /* Polierter Boden für einen Raum. "kraft" sagt je Stelle, wie klar er spiegelt (GLSL, o = Ort). */
  boden(szene, b, t, kraft) { const m = new THREE.Mesh(new THREE.PlaneGeometry(b, t).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: "varying vec3 o; void main(){ vec4 p = modelMatrix * vec4(position,1.); o = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }", fragmentShader: `uniform sampler2D bild; uniform vec2 aufl; varying vec3 o; void main(){ vec2 t = gl_FragCoord.xy / aufl; t.x = 1. - t.x; vec2 e = vec2(0., 1.5) / aufl; vec3 c = texture2D(bild, t).rgb * .5 + texture2D(bild, t + e).rgb * .25 + texture2D(bild, t - e).rgb * .25; float k = 1.; ${kraft} gl_FragColor = vec4(c * k, 1.); }` })); m.position.y = .028; m.renderOrder = 1; m.visible = false; szene.add(m); return m; }
  /* R: { szene, boden, nurFarbe, live: { szene, blick } } */
  setzen(R) { this.raum = R; this.n = 0; }
  groesse(W, H, d, px) { const w = Math.max(2, W * d / px | 0), h = Math.max(2, H * d / px | 0); for (const z of [this.farbe, this.normal, this.fertig]) z.setSize(w, h); this.spiegel.setSize(w >> 1, h >> 1); this.bloom.setSize(w, h); this.aus.setSize(w, h); this.kanten.uniforms.resolution.value.set(w, h, 1 / w, 1 / h); this.u.aufl.value.set(w, h); this.w.wAufl.value.set(W, H); this.px = px; const f = px === 1 ? .7 : 1; this.kanten.uniforms.normalEdgeStrength.value = .26 * f; this.kanten.uniforms.depthEdgeStrength.value = .36 * f; }
  blende(x, y, radius, korn) { this.w.wMitte.value.set(x, innerHeight - y); this.w.wRadius.value = radius; this.w.wKorn.value = korn; }
  zeichnen() {
    const { r, kam } = this, { szene, boden, nurFarbe, live } = this.raum, n = this.n++; const schoen = this.schoen && !this.sparsam, an = nurFarbe.filter(o => o.visible), weg = v => { for (const o of an) o.visible = v; }; kam.updateMatrixWorld();
    if (live && n % (this.sparsam ? 16 : 4) === 1) { r.shadowMap.needsUpdate = n % 40 === 1; live.blick(this.liveKam); this.liveKam.updateMatrixWorld(); r.setRenderTarget(this.live); r.render(live.szene, this.liveKam); }
    r.shadowMap.needsUpdate = n % (this.sparsam ? 10 : 2) === 0;
    const fern = this.raum.fern || []; if (schoen) { for (const o of fern) o.userData.war = o.visible, o.visible = false; this.sk.matrixWorld.multiplyMatrices(this.S, kam.matrixWorld); this.sk.matrixWorldInverse.copy(this.sk.matrixWorld).invert(); this.sk.projectionMatrix.multiplyMatrices(this.F, kam.projectionMatrix); this.sk.projectionMatrixInverse.copy(this.sk.projectionMatrix).invert(); r.clippingPlanes = this.schnitt; r.setRenderTarget(this.spiegel); r.render(szene, this.sk); r.clippingPlanes = []; for (const o of fern) o.visible = o.userData.war; boden.visible = true; }
    r.setRenderTarget(this.farbe); r.render(szene, kam); boden.visible = false; weg(false); const hg = szene.background; szene.background = null; szene.overrideMaterial = this.normalen; r.setRenderTarget(this.normal); r.clear(); r.render(szene, kam); szene.overrideMaterial = null; szene.background = hg; weg(true);
    const u = this.kanten.uniforms; u.tDiffuse.value = this.farbe.texture; u.tDepth.value = this.farbe.depthTexture; u.tNormal.value = this.normal.texture; r.setRenderTarget(this.fertig); this.quad.render(r);
    if (schoen) this.bloom.render(r, null, this.fertig, 0, false); this.aus.render(r, null, this.fertig); r.setRenderTarget(null);
  }
}
