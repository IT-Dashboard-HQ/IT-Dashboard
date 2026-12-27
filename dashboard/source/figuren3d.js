import { THREE, Bauer, FARBE } from "./basis.js";

/* Sieben Menschen, je aus Gelenken gebaut. "voxel" = kantig, "rund" = weich modelliert.
   Kopfmaße: Mitte x/z = 0, Unterkante y = 0, Höhe .33. Blick nach +z. */
const D = "#1b1820";
export function gesicht(k, haut, o = {}) {
  k.box(.31, .33, .29, 0, 0, 0, haut);
  k.box(.05, .09, .05, -.165, .12, 0, haut).box(.05, .09, .05, .165, .12, 0, haut);
  k.box(.05, .06, .05, 0, .11, .155, o.nase || haut);
  if (!o.ohneAugen) { k.box(.075, .04, .012, -.075, .165, .146, "#f7f4ee", { r: 0 }).box(.075, .04, .012, .075, .165, .146, "#f7f4ee", { r: 0 }); k.box(.036, .044, .016, -.068, .163, .148, o.auge || D, { r: 0 }).box(.036, .044, .016, .068, .163, .148, o.auge || D, { r: 0 }); }
  k.box(.085, .02, .014, -.075, .222, .147, o.braue || D, { r: 0 }).box(.085, .02, .014, .075, .222, .147, o.braue || D, { r: 0 });
  k.box(.09, .018, .012, 0, .062, .146, o.mund || "#8a4a3e", { r: 0 });
}
export const brille = (k, f, rund, glas = "#cfe6f5") => {
  for (const s of [-1, 1]) { k.box(.125, rund ? .11 : .09, .014, s * .076, rund ? .125 : .137, .158, f, { r: rund ? .49 : 0 }); k.box(.092, rund ? .076 : .06, .018, s * .076, rund ? .142 : .152, .16, glas, { r: rund ? .49 : 0 }); k.box(.03, .032, .02, s * .07, .165, .162, D, { r: 0 }); k.box(.012, .016, .17, s * .164, .19, .08, f, { r: 0 }); }
  k.box(.04, .016, .016, 0, .185, .16, f, { r: 0 });
};

export const LOOK = {
  // Chef mit Stil: zurückgelegtes Haar mit grauen Schläfen, Dreitagebart, Hornbrille, offenes Hemd, Sakko
  leiter: { haut: "#d9a583", aermel: "#27406e", hose: "#343a4a", schuh: "#7a4a2c", rumpf: "#27406e", breit: 1.04,
    kopf(k) { gesicht(k, "#d9a583", { ohneAugen: true, braue: "#3a2a22" });
      k.box(.325, .1, .27, 0, .24, -.03, "#8f949e").box(.325, .13, .1, 0, .12, -.115, "#8f949e");
      k.box(.315, .1, .3, 0, .29, -.015, "#3a2720").box(.29, .1, .22, 0, .36, -.03, "#46302a", { rx: -.12 }).box(.27, .1, .12, .01, .375, .09, "#553b31", { rx: -.42 }).box(.1, .06, .2, .07, .44, .0, "#634639", { rx: -.2 });
      k.box(.27, .075, .05, 0, -.005, .125, "#5b463c").box(.03, .15, .16, -.15, .0, .05, "#6b5a52").box(.03, .15, .16, .15, .0, .05, "#6b5a52").box(.12, .02, .02, 0, .085, .148, "#5b463c");
      brille(k, "#15161c"); },
    koerper(b) { b.box(.2, .5, .03, 0, .06, .125, "#f3f4f8").box(.07, .12, .035, 0, .46, .13, "#d9a583"); b.box(.07, .44, .035, -.12, .1, .13, "#1f345b", { rz: -.1 }).box(.07, .44, .035, .12, .1, .13, "#1f345b", { rz: .1 }); b.box(.07, .045, .02, .16, .36, .137, FARBE.leiter); b.box(.4, .045, .27, 0, 0, 0, "#6b4227"); },
    links(a) { a.box(.13, .035, .13, 0, .03, 0, "#cfd4de").box(.06, .05, .02, 0, .02, .065, "#11131a"); } },
  // Security: platinblonder Undercut, Bomberjacke, Funkohrhörer, Ausweis am Band
  security: { haut: "#c99272", aermel: "#262a35", hose: "#3f4438", schuh: "#17181d", rumpf: "#262a35", breit: 1,
    kopf(k) { gesicht(k, "#c99272", { braue: "#6b5a44", mund: "#a3483f" });
      k.box(.322, .14, .26, 0, .17, -.035, "#5c5146").box(.33, .09, .31, 0, .29, -.005, "#efe6c8").box(.24, .08, .2, -.05, .37, 0, "#fbf4dc").box(.17, .1, .06, -.1, .24, .14, "#efe6c8", { rz: .25 });
      k.box(.03, .07, .05, .19, .12, .02, "#0f1014").box(.014, .12, .014, .185, .01, -.03, "#0f1014", { r: 0 }).box(.02, .02, .02, -.185, .1, .02, "#e8c95a"); },
    koerper(b) { b.box(.035, .5, .03, 0, .05, .125, FARBE.security).box(.36, .06, .2, 0, .51, -.01, "#3a4050"); b.box(.46, .055, .27, 0, .0, 0, "#3a4050"); b.box(.02, .24, .012, -.07, .28, .137, FARBE.security, { rz: .28, r: 0 }).box(.02, .24, .012, .07, .28, .137, FARBE.security, { rz: -.28, r: 0 }); b.box(.1, .13, .018, 0, .16, .142, "#ffffff").box(.05, .05, .02, 0, .22, .145, "#c99272").box(.07, .014, .02, 0, .185, .146, "#30343f"); b.box(.2, .2, .015, 0, .24, -.135, FARBE.security).box(.12, .12, .02, 0, .28, -.138, "#262a35"); },
    arm(a, s) { a.box(.135, .06, .135, 0, .14, 0, FARBE.security); }, bein(l) { l.box(.05, .16, .13, .09, .1, 0, "#33382d"); } },
  // Compliance: Seitenscheitel, runde Goldbrille mit Kette, Weste, Krawatte, Ärmelhalter, Tablet mit Prüfliste
  compliance: { haut: "#e6bd97", aermel: "#f1f2f7", hose: "#2c2f3b", schuh: "#23202a", rumpf: "#f1f2f7", breit: .94, ding: "tablet",
    kopf(k) { gesicht(k, "#e6bd97", { ohneAugen: true, braue: "#1d1a1e" });
      k.box(.325, .17, .25, 0, .17, -.04, "#1f1b22").box(.33, .085, .31, 0, .285, 0, "#26212a").box(.2, .07, .3, .06, .35, 0, "#2f2933").box(.15, .06, .05, .07, .265, .145, "#26212a", { rz: -.18 });
      brille(k, "#d9ab4a", true); k.box(.01, .16, .01, -.185, .02, .05, "#d9ab4a", { r: 0 }).box(.01, .16, .01, .185, .02, .05, "#d9ab4a", { r: 0 }); },
    koerper(b) { b.box(.41, .48, .262, 0, .03, 0, "#5a45a8").box(.12, .3, .02, 0, .28, .128, "#f1f2f7").box(.05, .32, .025, 0, .2, .138, "#1f1b2e").box(.065, .05, .03, 0, .5, .13, "#1f1b2e"); for (let i = 0; i < 3; i++) b.box(.02, .02, .015, .045, .06 + i * .07, .137, "#d9ab4a", { r: 0 }); b.box(.1, .015, .015, -.12, .24, .137, "#d9ab4a", { r: 0 }).box(.41, .04, .264, 0, 0, 0, "#23202a"); },
    arm(a) { a.box(.135, .03, .135, 0, .04, 0, "#1f1b2e"); } },
  // Netzwerk: kurze Twists, Headset um den Kopf, Hoodie, Kabelrolle über der Schulter
  network: { haut: "#7d5039", aermel: "#2f6fc4", hose: "#39465f", schuh: "#f2f4f8", rumpf: "#2f6fc4", breit: 1, ding: "tester",
    kopf(k) { gesicht(k, "#7d5039", { nase: "#744935", mund: "#5a2f28" });
      k.box(.32, .1, .29, 0, .27, -.005, "#1a1518"); for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) k.box(.05, .07 + ((i * 7 + j * 3) % 4) * .014, .05, -.128 + i * .064, .345, -.128 + j * .06, (i + j) % 3 ? "#1f191c" : "#2c2326", { rz: (i - 2) * -.12, rx: (j - 2) * .12 });
      k.box(.325, .12, .1, 0, .15, -.115, "#1a1518"); k.box(.36, .035, .05, 0, .425, 0, "#e9edf4").box(.03, .26, .05, -.182, .17, 0, "#e9edf4").box(.03, .26, .05, .182, .17, 0, "#e9edf4").box(.05, .13, .12, -.185, .1, 0, FARBE.network).box(.05, .13, .12, .185, .1, 0, FARBE.network).box(.018, .018, .16, -.19, .08, .08, "#e9edf4", { r: 0 }).box(.05, .03, .03, -.165, .068, .165, "#15171d"); },
    koerper(b) { b.box(.32, .11, .2, 0, .5, -.06, "#285fa9").box(.28, .13, .02, 0, .08, .128, "#285fa9"); b.box(.012, .16, .012, -.05, .36, .137, "#f2f4f8", { r: 0 }).box(.012, .13, .012, .05, .39, .137, "#f2f4f8", { r: 0 }); b.ring(.2, .028, -.11, .3, .0, "#f0b83a", { rz: .3, rx: 1.35, ry: .55 }).ring(.2, .02, -.11, .27, .01, "#d99c24", { rz: .3, rx: 1.35, ry: .55 }); },
    arm(a) { a.box(.13, .04, .13, 0, 0, 0, "#285fa9"); } },
  // Cloud: wolkig-heller Lockenkopf, Grobstrick in Eisblau, Laptop unter dem Arm
  cloud: { haut: "#f0c6a6", aermel: "#d8f1f3", hose: "#2f5560", schuh: "#ffffff", rumpf: "#d8f1f3", breit: .95, ding: "laptop",
    kopf(k) { gesicht(k, "#f0c6a6", { braue: "#b48f5e", mund: "#c25a55", auge: "#1d5a63" });
      const w = [[0, .37, -.02, .15], [-.12, .35, .03, .12], [.12, .36, .02, .125], [-.17, .24, -.05, .12], [.17, .25, -.05, .12], [0, .25, -.15, .16], [-.13, .13, -.12, .11], [.13, .12, -.12, .11], [-.06, .35, .11, .09], [.06, .37, .1, .095], [-.17, .1, -.03, .085], [.17, .1, -.03, .085], [0, .1, -.16, .12]];
      w.forEach(([x, y, z, r], i) => k.kugel(r, x, y, z, ["#f6ead0", "#fdf5e3", "#eedcb6"][i % 3])); k.kugel(.02, -.19, .06, .03, FARBE.cloud).kugel(.02, .19, .06, .03, FARBE.cloud); },
    koerper(b) { b.box(.3, .09, .24, 0, .5, 0, "#eefafb").box(.47, .07, .275, 0, .3, 0, FARBE.cloud).box(.47, .03, .275, 0, .23, 0, "#ffffff").box(.46, .06, .27, 0, 0, 0, "#c2e4e8"); },
    arm(a) { a.box(.135, .05, .135, 0, .13, 0, FARBE.cloud).box(.13, .05, .13, 0, 0, 0, "#c2e4e8"); } },
  // On-Prem: Vollbart, Schutzbrille hochgeschoben, Holzfällerhemd, Werkzeuggurt, Akkuschrauber
  onprem: { haut: "#c98e69", aermel: "#2f7a4f", hose: "#4a4436", schuh: "#6b4a2a", rumpf: "#2f7a4f", breit: 1.12, ding: "schrauber", hochgekrempelt: true,
    kopf(k) { gesicht(k, "#c98e69", { braue: "#4a2f20" });
      k.box(.325, .12, .28, 0, .23, -.02, "#4f3323").box(.31, .07, .3, 0, .315, 0, "#5d3d2a").box(.24, .04, .2, 0, .375, .02, "#6b4731");
      k.box(.33, .14, .2, 0, -.03, .07, "#4f3323").box(.26, .08, .06, 0, -.07, .13, "#5d3d2a").box(.17, .03, .03, 0, .085, .15, "#4f3323").box(.08, .016, .02, 0, .062, .172, "#8a4a3e", { r: 0 });
      k.box(.335, .035, .3, 0, .27, 0, "#22252d").box(.13, .085, .05, -.072, .262, .15, "#22252d").box(.13, .085, .05, .072, .262, .15, "#22252d").box(.1, .055, .056, -.072, .277, .154, "#a8f0c6", { art: "licht" }).box(.1, .055, .056, .072, .277, .154, "#a8f0c6", { art: "licht" }); },
    koerper(b) { for (const y of [.1, .26, .42]) b.box(.462, .03, .256, 0, y, 0, "#24603d", { r: 0 }); for (const x of [-.14, 0, .14]) b.box(.03, .54, .256, x, .01, 0, "#24603d", { r: 0 }); b.box(.12, .1, .03, 0, .46, .12, "#e8e4d8"); b.box(.5, .08, .3, 0, -.03, 0, "#8a5a2c").box(.11, .17, .08, -.24, -.13, .06, "#6f4722").box(.11, .17, .08, .24, -.13, .06, "#6f4722").box(.09, .07, .03, 0, -.025, .15, "#d8dbe2").box(.025, .16, .025, -.26, .0, .06, "#c9ced9").box(.025, .12, .025, -.21, .0, .07, FARBE.onprem).box(.03, .14, .03, .25, .0, .06, "#d9483b"); },
    arm(a) { a.box(.14, .05, .14, 0, 0, 0, "#3b9161"); }, hand: "#d9a441" },
  // Dokumentation: Dutt mit Bleistift, große Brille, Senf-Cardigan, Buch
  docs: { haut: "#dcab8a", aermel: "#d9982c", hose: "#4a2f3a", schuh: "#5a3322", rumpf: "#f6efe2", breit: .94, ding: "buch",
    kopf(k) { gesicht(k, "#dcab8a", { ohneAugen: true, braue: "#7a3322", mund: "#b14a45" });
      k.box(.33, .2, .26, 0, .14, -.04, "#8c3b27").box(.33, .09, .31, 0, .285, 0, "#9c452d").box(.13, .06, .05, -.09, .26, .145, "#9c452d", { rz: .3 }).box(.13, .06, .05, .09, .26, .145, "#8c3b27", { rz: -.3 }).box(.04, .2, .07, -.165, .02, .06, "#9c452d").box(.04, .2, .07, .165, .02, .06, "#8c3b27");
      k.kugel(.1, 0, .44, -.07, "#9c452d").kugel(.075, .03, .5, -.05, "#ab5236").box(.02, .34, .02, .02, .3, -.08, "#f2c230", { rz: 1.05, r: 0 }).box(.022, .04, .022, .165, .54, -.08, "#e88b8b", { rz: 1.05, r: 0 });
      brille(k, "#7a2f3a", true); },
    koerper(b) { b.box(.15, .54, .262, -.155, 0, 0, "#d9982c").box(.15, .54, .262, .155, 0, 0, "#d9982c").box(.44, .54, .06, 0, 0, -.105, "#d9982c"); for (let i = 0; i < 3; i++) b.box(.025, .025, .02, .085, .08 + i * .12, .137, "#6b3d17", { r: 0 }); b.box(.1, .11, .02, -.16, .06, .135, "#c4841f").box(.02, .1, .02, -.17, .12, .142, "#3a6bd0", { r: 0 }); b.box(.22, .06, .2, 0, .5, .0, "#f6efe2"); },
    arm(a) { a.box(.13, .05, .13, 0, 0, 0, "#c4841f"); } },
};

/* Rechte Hand: glattes dunkles Haar mit silberner Strähne, Weste über hellem Hemd, Fliege, Notizbuch */
LOOK.pc = { haut: "#e8b896", aermel: "#8fa62f", hose: "#2b3148", schuh: "#f2f4f8", rumpf: "#8fa62f", breit: 1, ding: "laptop",
  kopf(k) { gesicht(k, "#e8b896", { braue: "#7d3a20", mund: "#b14a45" });
    k.box(.33, .18, .26, 0, .14, -.04, "#8a3f22").box(.335, .1, .31, 0, .285, 0, "#a34e2a").box(.29, .07, .27, .02, .365, -.01, "#b85c34", { rx: -.08 }).box(.17, .07, .06, -.06, .27, .147, "#a34e2a", { rz: .2 });
    k.box(.03, .11, .11, -.185, .1, .01, "#15171d").box(.03, .11, .11, .185, .1, .01, "#15171d").box(.02, .06, .06, -.2, .125, .01, "#c3e04f", { art: "licht" }).box(.02, .06, .06, .2, .125, .01, "#c3e04f", { art: "licht" }).box(.035, .24, .05, -.18, .2, .01, "#15171d").box(.035, .24, .05, .18, .2, .01, "#15171d").box(.39, .035, .05, 0, .43, .01, "#15171d").box(.018, .018, .14, -.185, .06, .09, "#15171d", { r: 0 }); },
  koerper(b) { b.box(.32, .12, .2, 0, .5, -.06, "#74882a").box(.28, .13, .02, 0, .08, .128, "#74882a").box(.012, .16, .012, -.05, .36, .137, "#f2f4f8", { r: 0 }).box(.012, .13, .012, .05, .39, .137, "#f2f4f8", { r: 0 }).box(.15, .1, .015, 0, .24, .13, "#1d2433").box(.11, .06, .016, 0, .26, .131, "#c3e04f", { art: "licht" }).box(.05, .025, .015, 0, .222, .13, "#1d2433"); },
  arm(a) { a.box(.135, .04, .135, 0, 0, 0, "#74882a"); } };

/* Zweiter Satz: gleiche Rollen, andere Typen. */
export const LOOK_B = {
  // Chefin: dunkler Longbob, Rollkragen unter hellem Blazer, schmale Brille
  leiter: { haut: "#e0b08e", aermel: "#c9cfdb", hose: "#232838", schuh: "#1a1c24", rumpf: "#c9cfdb", breit: .96,
    kopf(k) { gesicht(k, "#e0b08e", { ohneAugen: true, braue: "#2a1f22", mund: "#b03a48" });
      k.box(.34, .3, .24, 0, .05, -.05, "#2a1f24").box(.33, .09, .31, 0, .285, 0, "#33262c").box(.05, .26, .13, -.17, .0, .06, "#33262c").box(.05, .26, .13, .17, .0, .06, "#2a1f24").box(.2, .07, .05, -.06, .265, .15, "#33262c", { rz: .22 }); brille(k, "#ff5d8f"); },
    koerper(b) { b.box(.2, .54, .03, 0, .02, .122, "#1d2130").box(.2, .1, .19, 0, .5, .01, "#1d2130").box(.07, .44, .035, -.12, .1, .13, "#aab2c2", { rz: -.1 }).box(.07, .44, .035, .12, .1, .13, "#aab2c2", { rz: .1 }).box(.05, .05, .03, -.15, .4, .14, FARBE.leiter); },
    links(a) { a.box(.125, .035, .13, 0, .03, 0, "#d9ab4a").box(.06, .05, .02, 0, .02, .065, "#11131a"); } },
  // Security: kräftiger Mann, rasierter Kopf, Vollbart, Polo mit Wappen, Funkgerät
  security: { haut: "#a8714f", aermel: "#2a2f3d", hose: "#23262f", schuh: "#121318", rumpf: "#2a2f3d", breit: 1.16, ding: "funk", hochgekrempelt: true, krempel: "#2a2f3d",
    kopf(k) { gesicht(k, "#a8714f", { braue: "#1a1414", nase: "#9c6746" }); k.box(.318, .06, .285, 0, .275, -.01, "#8a5a3f").box(.33, .1, .2, 0, -.01, .065, "#1d1715").box(.2, .06, .05, 0, -.03, .135, "#1d1715").box(.16, .026, .03, 0, .085, .148, "#1d1715").box(.03, .07, .05, .195, .12, .02, "#0f1014").box(.012, .14, .012, .19, .0, -.03, "#0f1014", { r: 0 }); },
    koerper(b) { b.box(.3, .07, .22, 0, .51, .01, FARBE.security).box(.1, .16, .02, 0, .37, .128, "#1e222d").box(.02, .02, .02, 0, .45, .138, "#fff", { r: 0 }).box(.02, .02, .02, 0, .4, .138, "#fff", { r: 0 }).box(.1, .12, .02, -.14, .32, .13, FARBE.security).box(.06, .07, .022, -.14, .35, .131, "#ffffff").box(.51, .07, .28, 0, -.02, 0, "#14161c").box(.09, .06, .03, 0, -.015, .14, "#c9ced9").box(.08, .14, .07, .26, -.09, .05, "#14161c").box(.012, .1, .012, .27, .05, .05, "#0f1014", { r: 0 }); } },
  // Compliance: grauer Kurzhaarschnitt, violetter Blazer, Lesebrille, Klemmbrett
  compliance: { haut: "#d8a27f", aermel: "#5b46ad", hose: "#d9d5e6", schuh: "#3a2f63", rumpf: "#5b46ad", breit: .94, ding: "tablet",
    kopf(k) { gesicht(k, "#d8a27f", { ohneAugen: true, braue: "#8b8f9c", mund: "#a2464b" }); k.box(.33, .2, .25, 0, .13, -.045, "#aeb3c0").box(.33, .1, .31, 0, .285, 0, "#c4c9d4").box(.24, .06, .24, -.03, .37, -.01, "#d5d9e2").box(.16, .09, .05, .075, .25, .148, "#c4c9d4", { rz: -.35 }).kugel(.02, -.185, .07, .02, "#d9ab4a").kugel(.02, .185, .07, .02, "#d9ab4a"); brille(k, "#2c2546", true); },
    koerper(b) { b.box(.17, .5, .03, 0, .05, .122, "#f7f5ff").box(.08, .12, .034, 0, .46, .124, "#d8a27f").box(.07, .42, .035, -.11, .12, .13, "#49378f", { rz: -.12 }).box(.07, .42, .035, .11, .12, .13, "#49378f", { rz: .12 }).box(.05, .05, .02, .15, .38, .138, "#d9ab4a"); } },
  // Netzwerk: Zopf, Arbeitsweste mit Taschen, Kabeltester
  network: { haut: "#e3b08c", aermel: "#e8edf5", hose: "#2c3a55", schuh: "#2f6fc4", rumpf: "#e8edf5", breit: .97, ding: "tester",
    kopf(k) { gesicht(k, "#e3b08c", { braue: "#4a3524", mund: "#b14a45" }); k.box(.33, .2, .26, 0, .14, -.04, "#5a3f2a").box(.33, .09, .31, 0, .285, 0, "#6b4b33").box(.3, .06, .06, 0, .26, .14, "#6b4b33").box(.12, .12, .1, 0, .24, -.2, "#6b4b33").box(.1, .36, .09, 0, -.1, -.23, "#5a3f2a", { rx: .15 }).box(.105, .04, .1, 0, .2, -.215, FARBE.network).box(.03, .09, .09, -.18, .11, .01, "#15171d").box(.018, .018, .14, -.185, .08, .08, "#15171d", { r: 0 }); },
    koerper(b) { b.box(.15, .52, .265, -.15, .02, 0, "#2f6fc4").box(.15, .52, .265, .15, .02, 0, "#2f6fc4").box(.43, .52, .06, 0, .02, -.108, "#2f6fc4").box(.11, .1, .03, -.15, .08, .138, "#245aa3").box(.11, .1, .03, .15, .08, .138, "#245aa3").box(.09, .08, .03, .15, .32, .138, "#245aa3").box(.02, .12, .02, .13, .36, .15, "#f0b83a", { r: 0 }).box(.4, .03, .27, 0, .24, 0, "#dfe9f7", { r: 0 }); b.box(.02, .5, .02, 0, .02, .13, "#b9c4d6", { r: 0 }); } },
  // Cloud: Beanie, Hoodie mit Wolke, Kopfhörer um den Hals
  cloud: { haut: "#c08a63", aermel: "#f2f6fa", hose: "#4a5670", schuh: "#2fd3dd", rumpf: "#f2f6fa", breit: 1, ding: "laptop",
    kopf(k) { gesicht(k, "#c08a63", { braue: "#2a1d18" }); k.box(.32, .1, .27, 0, .17, -.03, "#2a1d18").box(.345, .1, .325, 0, .235, 0, "#1fb3bd").box(.32, .13, .3, 0, .32, -.01, FARBE.cloud).box(.22, .06, .2, 0, .44, -.02, "#4fe0e8").box(.07, .05, .012, 0, .26, .165, "#fff").box(.2, .03, .04, 0, -.02, .12, "#2a1d18"); },
    koerper(b) { b.box(.34, .1, .22, 0, .5, -.03, "#dbe4ee").box(.36, .05, .26, 0, .56, .0, "#262b38").box(.09, .12, .08, -.16, .47, .1, FARBE.cloud).box(.09, .12, .08, .16, .47, .1, FARBE.cloud); b.box(.2, .07, .015, 0, .24, .13, FARBE.cloud).box(.1, .06, .016, -.03, .29, .13, FARBE.cloud).box(.07, .04, .016, .04, .295, .13, FARBE.cloud).box(.28, .12, .02, 0, .05, .128, "#dbe4ee"); },
    arm(a) { a.box(.125, .04, .13, 0, 0, 0, "#dbe4ee"); } },
  // On-Prem: Kappe, Latzhose, Handschuhe, Schraubendreher
  onprem: { haut: "#dba37e", aermel: "#e3dccb", hose: "#2c5f48", schuh: "#7a5230", rumpf: "#e3dccb", breit: 1.08, ding: "schrauber", hochgekrempelt: true, krempel: "#cfc6b1", hand: "#4b5163",
    kopf(k) { gesicht(k, "#dba37e", { braue: "#7a4b2a" }); k.box(.325, .13, .25, 0, .15, -.04, "#8a5832").box(.335, .13, .31, 0, .27, -.005, "#2f7a4f").box(.28, .03, .16, 0, .275, .2, "#256340").box(.11, .07, .015, 0, .31, .153, "#fff").box(.25, .05, .05, 0, .005, .125, "#8a5832").box(.17, .035, .035, 0, .08, .15, "#8a5832"); },
    koerper(b) { b.box(.34, .36, .27, 0, 0, 0, "#2c5f48").box(.06, .3, .275, -.13, .3, 0, "#2c5f48").box(.06, .3, .275, .13, .3, 0, "#2c5f48").box(.05, .05, .02, -.13, .32, .142, "#e0c25a").box(.05, .05, .02, .13, .32, .142, "#e0c25a").box(.18, .15, .02, 0, .14, .14, "#234d3a").box(.02, .14, .02, .05, .2, .152, "#d9483b", { r: 0 }).box(.02, .12, .02, .0, .2, .152, "#c9ced9", { r: 0 }); } },
  // Dokumentation: dunkle Locken, runde Brille, grüne Strickjacke, Tasche
  docs: { haut: "#8a5b40", aermel: "#f0b53c", hose: "#3a3f55", schuh: "#8a4a2f", rumpf: "#f0b53c", breit: .97, ding: "buch",
    kopf(k) { gesicht(k, "#8a5b40", { ohneAugen: true, braue: "#1c1416", nase: "#80533a", mund: "#8c3a35" }); [[0, .36, -.02, .14], [-.13, .31, .0, .12], [.13, .31, .0, .12], [0, .22, -.16, .15], [-.14, .16, -.1, .11], [.14, .16, -.1, .11], [-.07, .34, .1, .09], [.07, .35, .09, .09]].forEach(([x, y, z, r], i) => k.kugel(r, x, y, z, i % 2 ? "#2a1d20" : "#352529")); k.box(.36, .05, .33, 0, .25, .0, FARBE.security); brille(k, "#e0c25a", true); },
    koerper(b) { b.box(.2, .1, .2, 0, .5, .01, "#dca42f").box(.45, .06, .265, 0, .0, 0, "#dca42f"); for (const y of [.12, .24, .36]) b.box(.425, .025, .262, 0, y, 0, "#dca42f", { r: 0 }); b.box(.05, .62, .02, .02, .02, .135, "#6b4227", { rz: .55, r: 0 }).box(.12, .2, .24, -.27, -.16, 0, "#8a5a34").box(.125, .1, .245, -.27, -.05, 0, "#6b4227"); },
    arm(a) { a.box(.125, .04, .13, 0, 0, 0, "#dca42f"); } },
};

const DING = {
  funk(d) { d.box(.07, .15, .05, 0, -.05, .05, "#15171d").box(.012, .13, .012, -.02, .09, .05, "#15171d", { r: 0 }).box(.045, .04, .01, 0, .03, .078, "#ffb37a", { art: "licht" }); },
  tablet(d) { const r = -.5, p = (w, h, u, v, n, f, o = {}) => d.box(w, h, .008, u, .11 + v * .878 + n * .479 - h / 2, .09 - v * .479 + n * .878, f, { rx: r, r: 0, ...o });
    d.box(.26, .34, .022, 0, -.06, .09, "#1b1d27", { rx: r }); p(.23, .3, 0, 0, .014, "#efeaff", { art: "licht" });
    for (let i = 0; i < 4; i++) p(.034, .034, -.075, .1 - i * .066, .02, i < 3 ? "#35b873" : "#b7aee0", { art: "licht" }), p(.11 - i % 2 * .03, .018, .03 - i % 2 * .015, .1 - i * .066, .02, "#6f66a0", { art: "licht" }); },
  tester(d) { d.box(.09, .17, .05, 0, -.07, .05, "#f0b83a").box(.065, .055, .01, 0, .03, .077, "#7df0ff", { art: "licht" }); for (let i = 0; i < 3; i++) d.box(.014, .014, .01, -.02 + i * .02, -.01, .078, "#15171d", { r: 0 }); d.box(.014, .12, .014, 0, .1, .05, "#2f6fc4", { r: 0 }); },
  laptop(d) { d.box(.03, .24, .34, .02, -.1, .08, "#c7ced9").box(.032, .06, .06, .03, .0, .08, "#ffffff", { art: "licht" }); },
  schrauber(d) { d.box(.05, .13, .06, 0, -.09, .03, "#22252d").box(.06, .07, .18, 0, .03, .08, FARBE.onprem).box(.075, .05, .09, 0, -.13, .03, "#2f343f").box(.02, .02, .09, 0, .055, .21, "#c9ced9", { r: 0 }); },
  buch(d) { d.box(.2, .27, .055, 0, -.08, .07, "#3a5fae").box(.185, .25, .058, .012, -.07, .07, "#fbf5e6").box(.2, .27, .01, 0, -.08, .1, "#3a5fae").box(.1, .02, .012, 0, .08, .102, FARBE.docs, { r: 0 }); },
  tasse(d) { d.zyl(.045, .04, .1, 0, -.02, .05, "#f4f4f6").box(.02, .05, .02, .055, .0, .05, "#f4f4f6"); },
};

export function figur(id, stil = "voxel", satz = "A") {
  const L = satz === "B" ? LOOK_B[id] : LOOK[id], R = stil === "rund" ? .24 : 0, neu = () => new Bauer(R), wurzel = new THREE.Group(), j = {};
  const gelenk = (eltern, x, y, z) => { const g = new THREE.Group(); g.position.set(x, y, z); eltern.add(g); return g; };
  const w = L.breit, haengen = (g, b) => g.add(b.fertig());
  j.huefte = gelenk(wurzel, 0, .86, 0);
  haengen(j.huefte, neu().box(.36 * w, .16, .24, 0, -.08, 0, L.hose));
  for (const [s, n] of [[-1, "L"], [1, "R"]]) {
    const o = j["b" + n] = gelenk(j.huefte, s * .1 * w, 0, 0), b1 = neu().box(.165, .45, .19, 0, -.43, 0, L.hose); if (L.bein) { const t = { box: (a, h, d, x, y, z, f, op) => b1.box(a, h, d, x * s, y - .4, z, f, op) }; L.bein(t); } haengen(o, b1);
    const u = j["k" + n] = gelenk(o, 0, -.42, 0);
    haengen(u, neu().box(.145, .42, .165, 0, -.39, 0, L.hose).box(.15, .08, .29, 0, -.44, .05, L.schuh).box(.156, .025, .3, 0, -.445, .05, L.schuh === "#ffffff" || L.schuh === "#f2f4f8" ? "#c9d2de" : "#efe9dc", { r: 0 }));
  }
  j.rumpf = gelenk(j.huefte, 0, .06, 0);
  const b = neu().box(.43 * w, .56, .25, 0, 0, 0, L.rumpf).box(.13, .1, .13, 0, .54, 0, L.haut); L.koerper(b); haengen(j.rumpf, b);
  j.kopf = gelenk(j.rumpf, 0, .61, .01); const k = neu(); L.kopf(k); haengen(j.kopf, k);
  for (const [s, n] of [[-1, "L"], [1, "R"]]) {
    const o = j["a" + n] = gelenk(j.rumpf, s * (.27 * w), .51, 0); haengen(o, neu().box(.13, .32, .15, 0, -.28, 0, L.aermel));
    const u = j["u" + n] = gelenk(o, 0, -.27, 0), a = neu().box(.115, .26, .125, 0, -.24, 0, L.hochgekrempelt ? L.haut : L.aermel);
    if (L.hochgekrempelt) a.box(.13, .07, .14, 0, -.05, 0, L.krempel || "#3b9161");
    if (L.arm && !L.hochgekrempelt) { const t = { box: (p, h, d, x, y, z, f, op) => a.box(p, h, d, x, y - .24, z, f, op) }; L.arm(t, s); }
    if (n === "L" && L.links) L.links({ box: (p, h, d, x, y, z, f, op) => { a.box(p, h, d, x, y - .26, z, f, op); return { box: (...r) => a.box(r[0], r[1], r[2], r[3], r[4] - .26, r[5], r[6], r[7]) }; } });
    haengen(u, a); const h = j["h" + n] = gelenk(u, 0, -.27, 0); haengen(h, neu().box(.1, .1, .11, 0, -.06, .005, L.hand || L.haut));
  }
  const ding = {}; for (const [n, hand] of [[L.ding, id === "cloud" ? "hL" : "hR"], ["tasse", "hR"]]) if (n) { const d = neu(); DING[n](d); const g = d.fertig(); g.visible = false; if (n !== "laptop") g.rotation.x = Math.PI / 2 * .9; j[hand].add(g); ding[n] = g; }
  wurzel.userData = { id, L, j, ding, phase: id.length * 1.7 };
  return wurzel;
}

/* Haltungen. t in Sekunden. Winkel um x: negativ = nach vorn. */
const S = Math.sin;
export function pose(f, name, t) {
  const { j, ding, phase, id, L } = f.userData, p = t + phase;
  const setz = (g, x = 0, y = 0, z = 0) => { g.rotation.x += (x - g.rotation.x) * .35; g.rotation.y += (y - g.rotation.y) * .35; g.rotation.z += (z - g.rotation.z) * .35; };
  let hy = .86, r = [0, 0, 0], ko = [S(p * .7) * .04, S(p * .43) * .12, 0], aL = [0, 0, -.07], aR = [0, 0, .07], uL = [-.12], uR = [-.12], bL = [0], bR = [0], kL = [0], kR = [0], zeigt = null;
  const atmen = S(p * 1.8) * .012;
  if (name === "tippen" || name === "sitzen" || name === "sofa") {
    hy = name === "sofa" ? .46 : .54; bL = [-1.5, 0, -.06]; bR = [-1.5, 0, .06]; kL = [1.5]; kR = [1.5];
    if (name === "tippen") { r = [.1, 0, 0]; aL = [-.72 + S(p * 9) * .03, 0, .1]; aR = [-.72 + S(p * 9 + 2) * .03, 0, -.1]; uL = [-.95 + S(p * 11) * .07]; uR = [-.95 + S(p * 13 + 1) * .07]; ko = [.1 + S(p * .6) * .05, S(p * .5) * .18, 0]; }
    if (name === "sofa") { r = [-.16, 0, 0]; aR = [-.5, 0, -.1]; uR = [-1.35 + S(p * .5) * .25]; zeigt = "tasse"; ko = [.05, S(p * .3) * .3, 0]; }
  } else if (name === "gehen") {
    const s = S(t * 8.4); hy = .85 + Math.abs(S(t * 8.4)) * .02; bL = [s * .62]; bR = [-s * .62]; kL = [Math.max(0, -S(t * 8.4 - .9)) * .85]; kR = [Math.max(0, S(t * 8.4 - .9)) * .85]; aL = [-s * .5, 0, -.07]; aR = [s * .5, 0, .07]; uL = uR = [-.35]; r = [.05, 0, 0]; ko = [0, 0, 0];
  } else if (name === "reden") {
    aR = [-.62 + S(p * 3.1) * .28, 0, .12 + S(p * 2.3) * .1]; uR = [-1.15 + S(p * 3.7) * .3]; aL = [-.25 + S(p * 2.1) * .12, 0, -.12]; uL = [-.75]; ko = [S(p * 4.2) * .07, S(p * 1.4) * .14, 0]; r = [.03, S(p * 1.3) * .08, 0];
  } else if (name === "hoeren") { aL = [-.42, 0, .28]; aR = [-.42, 0, -.28]; uL = [-1.45, .5, 0]; uR = [-1.45, -.5, 0]; ko = [.05 + Math.max(0, S(p * 2.6)) * .13, .0, .05]; }
  else if (name === "kaffee") { aR = [-.45, 0, .05]; uR = [-1.5 + S(p * .6) * .3]; zeigt = "tasse"; aL = [.08, 0, -.12]; }
  else if (name === "werken") { aL = [-.95, 0, .12]; aR = [-1.05 + S(p * 5) * .08, 0, -.05]; uL = [-.55 + S(p * 2) * .1]; uR = [-.5 + S(p * 5 + 1) * .12]; r = [.13, S(p * .8) * .14, 0]; ko = [.22, S(p * .7) * .12, 0]; zeigt = L.ding === "laptop" ? null : L.ding; }
  else if (name === "praesentieren") { aL = [.2, 0, -.18]; uL = [-.4]; aR = [-1.35 + S(p * 1.2) * .16, 0, .35]; uR = [-.25]; ko = [-.05, .25 + S(p * .6) * .15, 0]; }
  else if (name === "lachen") { hy = .85 + Math.abs(S(p * 9)) * .025; r = [-.1 + S(p * 9) * .05, 0, 0]; ko = [-.22 + S(p * 9) * .07, 0, S(p * 4.5) * .06]; aL = [-.55, 0, .2]; aR = [-.55, 0, -.2]; uL = [-1.2, .45, 0]; uR = [-1.2, -.45, 0]; }
  else if (name === "lachensofa") { hy = .46; bL = [-1.5, 0, -.06]; bR = [-1.5, 0, .06]; kL = [1.5]; kR = [1.5]; r = [-.2 + S(p * 9) * .06, 0, 0]; ko = [-.18 + S(p * 9) * .08, 0, S(p * 4.5) * .06]; aL = [-.5, 0, .2]; aR = [-.5, 0, -.2]; uL = [-1.1, .4, 0]; uR = [-1.1, -.4, 0]; }
  else if (name === "kicker") { aL = [-.85 + S(p * 7) * .12, 0, .06]; aR = [-.85 + S(p * 8.3 + 2) * .14, 0, -.06]; uL = [-.45 + S(p * 9) * .12]; uR = [-.45 + S(p * 10 + 1) * .14]; r = [.16 + S(p * 3) * .03, S(p * 2.2) * .1, 0]; ko = [.3, S(p * 2.7) * .16, 0]; }
  else if (name === "melden") { aR = [-2.75 + S(p * 5) * .1, 0, .12 + S(p * 5) * .1]; uR = [-.25 + S(p * 5) * .1]; aL = [0, 0, -.12]; ko = [-.05, S(p * 1.2) * .15, 0]; }
  else if (name === "stolz") { zeigt = L.ding; if (id === "cloud") { uL = [-.15]; aL = [.05, 0, -.1]; aR = [-.05, 0, .5]; uR = [-1.9, 0, 0]; aR = [-.1, 0, .3]; uR = [-.7]; } else if (L.ding) { aR = [-.35, 0, .03]; uR = [-1.15]; aL = [0, 0, -.12]; } else { aL = [.1, 0, -.22]; uL = [-.9, .0, .9]; aR = [-.3, 0, .1]; uR = [-.5]; } }
  else if (name === "pingpong") { const u = S(p * 6); aR = [-1.15 + u * .5, u * .5, -.1]; uR = [-.75 - u * .3]; aL = [-.4, 0, -.25]; uL = [-.9]; r = [.12, u * .22, 0]; bL = [-.18]; bR = [.12]; hy = .83 + Math.abs(u) * .03; ko = [.05, S(p * 3) * .2, 0]; }
  else if (name === "essen") { hy = .54; bL = [-1.5, 0, -.06]; bR = [-1.5, 0, .06]; kL = [1.5]; kR = [1.5]; const u = Math.max(0, S(p * 1.1)); r = [.12, 0, 0]; aL = [-.6, 0, .1]; uL = [-1.1]; aR = [-.7 - u * .35, 0, -.12]; uR = [-1.05 - u * .95]; ko = [.12 - u * .1, S(p * .4) * .3, 0]; }
  else if (name === "zocken") { aL = [-.8, 0, .16]; aR = [-.8 + S(p * 12) * .04, 0, -.16]; uL = [-.55 + S(p * 6) * .16, S(p * 5) * .2, 0]; uR = [-.55 + (S(p * 15) > .4 ? .16 : 0)]; r = [.12, S(p * 2.6) * .12, S(p * 1.9) * .06]; ko = [.1, 0, S(p * 1.9) * .08]; }
  else if (name === "darts") { const u = (p * .45) % 1; aR = u < .7 ? [-1.75, 0, 0] : u < .8 ? [-1.1, 0, 0] : [-.9, 0, 0]; uR = u < .7 ? [-1.9 + S(p * 4) * .05] : [-.1]; aL = [0, 0, -.12]; r = [.04, .2, 0]; ko = [-.03, -.1, 0]; }
  else if (name === "giessen") { aR = [-1.05, 0, -.1]; uR = [-.5 + S(p * 1.4) * .1]; aL = [.1, 0, -.2]; r = [.14, 0, 0]; ko = [.24, 0, 0]; zeigt = "tasse"; }
  else if (name === "boxen") { const q = S(p * 7), z = S(p * 7 + 3.14); aL = [-1.25 - Math.max(0, q) * .35, 0, .2]; uL = [-1.9 + Math.max(0, q) * 1.7]; aR = [-1.25 - Math.max(0, z) * .35, 0, -.2]; uR = [-1.9 + Math.max(0, z) * 1.7]; r = [.1, q * .28, 0]; hy = .84 + Math.abs(S(p * 7)) * .03; bL = [-.2]; bR = [.25]; kR = [.2]; ko = [.05, -q * .2, 0]; }
  else if (name === "jubeln") { hy = .86 + Math.abs(S(p * 7)) * .13; aL = [-2.85 + S(p * 11) * .15, 0, -.25]; aR = [-2.85 + S(p * 11 + 1) * .15, 0, .25]; uL = uR = [-.2]; ko = [-.18, S(p * 3) * .2, 0]; }
  else if (name === "liegen") { hy = .3; r = [-1.15, 0, 0]; ko = [.35, S(p * .3) * .2, 0]; bL = [-1.42, 0, -.04]; bR = [-1.5, 0, .1]; kL = [.12]; kR = [.3]; aL = [-.5, 0, .3]; uL = [-1.5, .5, 0]; aR = [-.45, 0, -.3]; uR = [-1.5, -.5, 0]; }
  else if (name === "schlafen") { hy = .46; bL = [-1.5, 0, -.1]; bR = [-1.5, 0, .1]; kL = [1.35]; kR = [1.5]; r = [-.32 + S(p * 1.1) * .02, 0, .12]; ko = [.42 + S(p * 1.1) * .04, .2, .28]; aL = [-.35, 0, .25]; uL = [-1.3, .5, 0]; aR = [-.35, 0, -.25]; uR = [-1.3, -.5, 0]; }
  else if (name === "lesen") { hy = .46; bL = [-1.5, 0, -.06]; bR = [-1.6, .3, .06]; kL = [1.5]; kR = [1.3]; r = [-.1, 0, 0]; aL = [-.75, 0, .15]; uL = [-1.2]; aR = [-.75, 0, -.15]; uR = [-1.2 + (S(p * .5) > .96 ? .3 : 0)]; ko = [.28, S(p * .35) * .12, 0]; zeigt = ding.buch ? "buch" : null; }
  else if (name === "laeuten") { const zug = f.userData.zug || 0; aR = [-2.75 + zug * .95, 0, .05]; uR = [-.25 - zug * .5]; aL = [.1, 0, -.15]; r = [zug * .13, 0, 0]; ko = [-.25, 0, 0]; }
  j.huefte.position.y += (hy + atmen * .4 - j.huefte.position.y) * .35;
  if (f.userData.traegt) { aL = [-.6, 0, .1]; aR = [-.6, 0, -.1]; uL = [-.95, .22, 0]; uR = [-.95, -.22, 0]; zeigt = null; }
  setz(j.rumpf, ...r); setz(j.kopf, ...ko); setz(j.aL, ...aL); setz(j.aR, ...aR); setz(j.uL, ...uL); setz(j.uR, ...uR); setz(j.bL, ...bL); setz(j.bR, ...bR); setz(j.kL, ...kL); setz(j.kR, ...kR);
  for (const n in ding) ding[n].visible = n === zeigt;
}
