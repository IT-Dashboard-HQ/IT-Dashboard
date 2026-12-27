import { merke } from "./util.js";
/* Leise Bürogeräusche, alle hier gerechnet, keine Aufnahmen. Von Haus aus aus. Lauter wird es nur, wo die Kamera hinschaut. */
let A = null, aus = null, rausch = null; const an = () => merke.lies("geraeusche", false) === true, laut = () => Math.max(0, Math.min(1, merke.lies("geraeusche.laut", .5)));
function werk() { if (!an() || document.hidden || !navigator.userActivation || !navigator.userActivation.hasBeenActive) return null; try { if (!A) { A = new AudioContext(); aus = A.createGain(); const k = A.createDynamicsCompressor(); aus.connect(k).connect(A.destination); rausch = A.createBuffer(1, A.sampleRate, A.sampleRate); const d = rausch.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } if (A.state === "suspended") A.resume(); aus.gain.value = laut() * .9; return A; } catch { return null; } }
function ton(f, d, g, art = "sine", nach = 0, ziel) { const t = A.currentTime + nach, o = A.createOscillator(), v = A.createGain(); o.type = art; o.frequency.setValueAtTime(f, t); if (ziel) o.frequency.exponentialRampToValueAtTime(ziel, t + d); v.gain.setValueAtTime(g, t); v.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(v).connect(aus); o.start(t); o.stop(t + d + .02); }
function zisch(f, q, d, g, nach = 0, art = "bandpass") { const t = A.currentTime + nach, s = A.createBufferSource(), b = A.createBiquadFilter(), v = A.createGain(); s.buffer = rausch; b.type = art; b.frequency.value = f; b.Q.value = q; v.gain.setValueAtTime(g, t); v.gain.exponentialRampToValueAtTime(.0001, t + d); s.connect(b).connect(v).connect(aus); s.start(t, Math.random() * .6); s.stop(t + d + .02); }
const KLANG = {
  taste: g => zisch(2300 + Math.random() * 1500, 1.4, .035, .16 * g), schritt: g => { zisch(260 + Math.random() * 120, .9, .07, .3 * g, 0, "lowpass"); }, kicker: g => { zisch(900 + Math.random() * 900, 3, .05, .4 * g); ton(180 + Math.random() * 90, .06, .1 * g, "triangle"); }, pingpong: g => ton(900 + Math.random() * 260, .045, .12 * g, "sine", 0, 620),
  papier: g => { zisch(4200, .7, .12, .16 * g); zisch(3000, .7, .16, .12 * g, .1); }, kaffee: g => { zisch(5200, .5, 1.1, .08 * g); ton(118, .9, .04 * g, "sawtooth"); }, automat: g => { const f = [523, 659, 784, 988][Math.random() * 4 | 0]; ton(f, .08, .035 * g, "square"); ton(f * 1.5, .1, .03 * g, "square", .09); }, boxen: g => zisch(150, 1, .12, .55 * g, 0, "lowpass"), darts: g => { zisch(1400, 2, .04, .3 * g); }, alarm: g => { ton(740, .22, .09 * g, "triangle"); ton(587, .26, .09 * g, "triangle", .24); }, gut: g => { ton(660, .16, .07 * g); ton(880, .3, .07 * g, "sine", .14); }, stern: g => { [784, 988, 1175, 1568].forEach((f, i) => ton(f, .5, .055 * g, "sine", i * .11)); }, kater: g => ton(620, .3, .04 * g, "triangle", 0, 380),
};
export const Geraeusche = {
  an, laut, schalten(x) { merke.setze("geraeusche", x); if (x && werk()) KLANG.gut(1); }, lauter(x) { merke.setze("geraeusche.laut", x); if (werk()) KLANG.pingpong(1); },
  /* ort: Vektor im Büro. Die Nähe zählt zur Mitte des Bilds, der Zoom macht alles direkter */
  spiele(n, naehe = 1) { if (naehe > .03 && werk() && KLANG[n]) KLANG[n](naehe); },
};
/* Was im Büro gerade zu hören ist, folgt dem, was die Leute wirklich tun */
export class Klangbild {
  constructor(o) { Object.assign(this, o); this.uhr = {}; }
  naehe(p) { const [mitte, zoom] = this.blick(), d = Math.hypot(p.x - mitte.x, p.z - mitte.z); return Math.max(0, 1 - d / (15 / Math.max(.8, zoom) + 2)) * Math.min(1, .35 + zoom * .28); }
  tick(t) {
    if (!an() || !this.sichtbar()) return; for (const id in this.leute) { const m = this.leute[id], u = this.uhr[id] || 0; if (t < u) continue; const g = this.naehe(m.f.position), h = m.haltung; let was = null, dann = .5;
      if (m.pfad.length) { was = "schritt"; dann = .37 / (m.tempo || 1); } else if (h === "tippen" && this.amPlatz(id)) { was = "taste"; dann = Math.random() < .12 ? .5 + Math.random() * 1.2 : .08 + Math.random() * .13; } else if (h === "kicker") { was = "kicker"; dann = .3 + Math.random() * .9; } else if (h === "zocken") { was = "automat"; dann = .5 + Math.random() * 1.6; } else if (h === "boxen") { was = "boxen"; dann = .45; } else if (h === "darts") { was = "darts"; dann = 2.2; } else if (h === "kaffee" && Math.random() < .1) { was = "kaffee"; dann = 14; }
      this.uhr[id] = t + dann; if (was) Geraeusche.spiele(was, g); }
    if (this.w.ball && this.w.ball.visible && t > (this.uhr.ball || 0)) { this.uhr.ball = t + .53; Geraeusche.spiele("pingpong", this.naehe(this.w.ball.position)); }
  }
}
