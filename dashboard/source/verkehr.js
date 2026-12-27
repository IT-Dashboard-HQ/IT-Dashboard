/* Straßennetz und Verkehr: Kreuzungen, Gehsteige, Zebrastreifen und Autos, die auch abbiegen.
   Alle Wagen fahren nach demselben Takt. Die Startzeiten sind vorab so gewählt, dass sich keine zwei berühren (probe_verkehr.mjs). */
const RAND = 1.4;
const ohne = (von, bis, luecken) => { const r = []; let a = von; for (const [l, m] of [...luecken].sort((p, q) => p[0] - q[0])) { if (l > a) r.push([a, l]); a = Math.max(a, m); } if (a < bis) r.push([a, bis]); return r; };
const weit = ([a, b], d) => [a - d, b + d];
/* quer: Straßen entlang x als [z0, z1], laengs: Straßen entlang z als [x0, x1] */
export function strassennetz(b, y, weg, { quer, laengs, X, Z, gleis }) {
  const asphalt = "#2c3247", kante = "#c3cce2", strich = "#c9d0e4", zebra = "#dfe5f3", m = (a, c) => (a + c) / 2;
  const platte = (x0, x1, z0, z1, h, f, u = 0) => b.box(x1 - x0, h, z1 - z0, m(x0, x1), y + u, m(z0, z1), f);
  for (const [a, c] of quer) platte(X[0], X[1], a, c, .04, asphalt);
  for (const [a, c] of laengs) for (const [p, q] of ohne(Z[0], Z[1], quer)) platte(a, c, p, q, .04, asphalt);
  // Gehsteige enden an jeder Kreuzung; die Ecken gehören zur Querstraße
  for (const [a, c] of quer) for (const [p, q] of ohne(X[0], X[1], laengs)) { platte(p, q, a - RAND, a, .14, weg); platte(p, q, c, c + RAND, .14, weg); platte(p, q, a - .12, a, .16, kante); platte(p, q, c, c + .12, .16, kante); }
  for (const [a, c] of laengs) { for (const [p, q] of ohne(Z[0], Z[1], quer.map(s => weit(s, RAND)))) { platte(a - RAND, a, p, q, .14, weg); platte(c, c + RAND, p, q, .14, weg); } for (const [p, q] of ohne(Z[0], Z[1], quer)) { platte(a - .12, a, p, q, .16, kante); platte(c, c + .12, p, q, .16, kante); } }
  // Mittelstriche hören vor der Kreuzung auf
  const striche = (von, bis, luecken, f) => { for (const [p, q] of ohne(von, bis, luecken.map(s => weit(s, 3.4)))) for (let i = p + .6; i + 1.3 < q; i += 3) f(i, i + 1.3); };
  for (const [a, c] of quer) striche(X[0], X[1], laengs, (p, q) => platte(p, q, m(a, c) - .05, m(a, c) + .05, .02, strich, .04));
  for (const [a, c] of laengs) striche(Z[0], Z[1], quer, (p, q) => platte(m(a, c) - .05, m(a, c) + .05, p, q, .02, strich, .04));
  if (gleis) for (const d of [-.4, .4]) platte(X[0], X[1], gleis + d - .035, gleis + d + .035, .03, "#7d879f", .035);
  // Zebrastreifen an allen vier Armen, davor die Haltelinie auf der Spur, die ankommt (Rechtsverkehr)
  for (const [x0, x1] of laengs) for (const [z0, z1] of quer) {
    const nx = Math.floor((x1 - x0) / .85), nz = Math.floor((z1 - z0) / .85);
    for (const [p, q] of [[z0 - 2.2, z0 - .4], [z1 + .4, z1 + 2.2]]) for (let i = 0; i < nx; i++) { const x = m(x0, x1) + (i - (nx - 1) / 2) * .85; platte(x - .23, x + .23, p, q, .03, zebra, .045); }
    for (const [p, q] of [[x0 - 2.2, x0 - .4], [x1 + .4, x1 + 2.2]]) for (let i = 0; i < nz; i++) { const z = m(z0, z1) + (i - (nz - 1) / 2) * .85; platte(p, q, z - .23, z + .23, .03, zebra, .045); }
    platte(x0 + .3, m(x0, x1) - .2, z0 - 2.85, z0 - 2.65, .02, zebra, .045); platte(m(x0, x1) + .2, x1 - .3, z1 + 2.65, z1 + 2.85, .02, zebra, .045);
    platte(x0 - 2.85, x0 - 2.65, m(z0, z1) + .2, z1 - .3, .02, zebra, .045); platte(x1 + 2.65, x1 + 2.85, z0 + .3, m(z0, z1) - .2, .02, zebra, .045);
  }
  // Darf hier ein Haus stehen? Nie auf Straße oder Gehsteig.
  return (cx, cz, br, ti) => quer.every(([a, c]) => cz + ti / 2 < a - RAND - .2 || cz - ti / 2 > c + RAND + .2) && laengs.every(([a, c]) => cx + br / 2 < a - RAND - .2 || cx - br / 2 > c + RAND + .2);
}
/* Ein Weg aus Eckpunkten mit runden Kurven. In der Kurve fährt der Wagen langsamer. */
const FEIN = .25;
export function route(punkte, v) {
  const P = []; const linie = (a, c) => { const l = Math.hypot(c[0] - a[0], c[1] - a[1]), n = Math.max(1, Math.round(l / FEIN)); for (let i = 0; i < n; i++) P.push([a[0] + (c[0] - a[0]) * i / n, a[1] + (c[1] - a[1]) * i / n, 0]); };
  let vor = punkte[0]; for (let i = 1; i < punkte.length - 1; i++) { const [x, z, r] = punkte[i], a = punkte[i - 1], c = punkte[i + 1], e = p => { const l = Math.hypot(p[0] - x, p[1] - z); return [(p[0] - x) / l, (p[1] - z) / l]; }, u = e(a), w = e(c), von = [x + u[0] * r, z + u[1] * r], mx = x + (u[0] + w[0]) * r, mz = z + (u[1] + w[1]) * r; linie(vor, von); const n = Math.max(4, Math.round(r * Math.PI / 2 / FEIN)); for (let k = 0; k < n; k++) { const g = k / n * Math.PI / 2; P.push([mx - w[0] * r * Math.cos(g) - u[0] * r * Math.sin(g), mz - w[1] * r * Math.cos(g) - u[1] * r * Math.sin(g), 1]); } vor = [x + w[0] * r, z + w[1] * r]; }
  linie(vor, punkte.at(-1)); P.push([...punkte.at(-1), 0]);
  const n = P.length, tempo = P.map((_, i) => { let s = 0, k = 0; for (let j = Math.max(0, i - 14); j <= Math.min(n - 1, i + 14); j++) { s += P[j][2]; k++; } return v * (1 - .5 * Math.min(1, s / k * 1.6)); }), Zt = [0]; for (let i = 1; i < n; i++) Zt.push(Zt[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) / tempo[i]);
  const ri = P.map((_, i) => { const a = P[Math.max(0, i - 2)], c = P[Math.min(n - 1, i + 2)]; return Math.atan2(a[1] - c[1], c[0] - a[0]); });
  return { dauer: Zt[n - 1], ort(t) { if (t < 0 || t > Zt[n - 1]) return null; let a = 0, c = n - 1; while (c - a > 1) { const h = (a + c) >> 1; Zt[h] <= t ? a = h : c = h; } const f = (t - Zt[a]) / (Zt[c] - Zt[a] || 1); let d = ri[c] - ri[a]; d -= Math.round(d / (2 * Math.PI)) * 2 * Math.PI; return [P[a][0] + (P[c][0] - P[a][0]) * f, P[a][1] + (P[c][1] - P[a][1]) * f, ri[a] + d * f]; } };
}
/* Fahrplan: [Art, Farbe, Tempo, Startzeit, Eckpunkte]. Rechtsverkehr. */
const AO = -14.5, AW = -17.7, FO = 26.9, FW = 24.7, LN = -28.2, LS = -30.8;
export const GELAENDE = { takt: 60, netz: { quer: [[-19, -13.6], [23.5, 28]], laengs: [[-32, -27]], X: [-95, 95], Z: [-85, 85], gleis: AO }, plan: [
  ["bim", "", 6, 0, [[-92, AO], [92, AO]]],
  ["auto", "#3fa9ff", 7.5, 0, [[93, AW], [LS, AW, 4], [LS, FO, 4], [93, FO]]],
  ["kombi", "#dfe4ee", 7.5, 0, [[93, FW], [LN, FW, 2.4], [LN, AO, 2.4], [93, AO]]],
  ["auto", "#e8743b", 7.5, 0, [[93, AW], [-93, AW]]],
  ["kombi", "#4fdc8c", 7, 0, [[-93, FO], [93, FO]]],
  ["auto", "#c9d3e6", 7, 0, [[LS, -83], [LS, 83]]],
  ["auto", "#ffc145", 7.5, 0, [[LN, 83], [LN, -83]]],
  ["kombi", "#b5424f", 7, 0, [[-93, FO], [LN, FO, 4], [LN, AW, 4], [-93, AW]]],
  ["auto", "#8f7dff", 7.5, 0, [[LS, -83], [LS, FW, 2.4], [-93, FW]]],
  ["kombi", "#3f8fd0", 7, 0, [[93, FW], [-93, FW]]],
  ["auto", "#dfe4ee", 7.5, 0, [[93, AW], [LN, AW, 2.4], [LN, -83]]] ] };
export const UMGEBUNG = { takt: 48, netz: { quer: [[12.5, 17.5]], laengs: [[15.5, 20.5]], X: [-75, 75], Z: [-65, 65] }, plan: [
  ["bus", "", 5.5, 0, [[-73, 16.2], [73, 16.2]]],
  ["auto", "#3fa9ff", 7, 0, [[73, 13.8], [-73, 13.8]]],
  ["kombi", "#c9d3e6", 7, 0, [[19.2, 63], [19.2, -63]]],
  ["auto", "#e8743b", 7, 0, [[-73, 16.2], [16.8, 16.2, 2.4], [16.8, 63]]],
  ["kombi", "#4fdc8c", 7, 0, [[16.8, -63], [16.8, 13.8, 2.4], [-73, 13.8]]],
  ["auto", "#ffc145", 7, 0, [[-73, 16.2], [19.2, 16.2, 4], [19.2, -63]]] ] };
export const START = { GELAENDE: [0, 34.7, 29.2, 30.7, 57.7, 16.9, 53, 3.4, 21.9, 31.1, 32.6], UMGEBUNG: [0, 26.7, 42.1, 12.5, 19.4, 17] };
export function verkehr(w, name, y, bau, sichtbar) {
  const { takt, plan } = name === "GELAENDE" ? GELAENDE : UMGEBUNG, V = plan.map(([art, f, v, , p], i) => ({ g: bau(art, f), r: route(p, v), a: START[name][i] || 0 })); for (const { g } of V) w.szene.add(g);
  w.verkehr = V; w.ticks.push(t => { for (const { g, r, a } of V) { const o = r.ort((((t - a) % takt) + takt) % takt); g.visible = !!o; if (o) { g.position.set(o[0], y, o[1]); g.rotation.y = o[2]; } } }); return V.map(v => v.g);
}
