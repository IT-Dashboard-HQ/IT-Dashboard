/* Baut die Oberfläche: dashboard.js (Englisch, wie im Code) und dashboard.de.js (Texte aus ../languages/de.json).
   Aufruf im Ordner quelle: npm install, dann node bauen.mjs */
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
import * as esbuild from "esbuild"; import * as acorn from "acorn"; import * as walk from "acorn-walk";
const HIER = path.dirname(fileURLToPath(import.meta.url)), rein = (...o) => Object.assign(Object.create(null), ...o), OPT = { ecmaVersion: "latest", sourceType: "module" };

export function uebersetzen(quelle, tabelle, bezeichner) {
  const E = [], roh = t => t.replace(/\\/g, "\\\\").replace(/`/g, "\\`").replace(/\$\{/g, "\\${"), name = n => /^[\p{L}_$][\p{L}\p{N}_$]*$/u.test(n);
  walk.fullAncestor(acorn.parse(quelle, OPT), (n, _, eltern) => {
    const p = eltern[eltern.length - 2];
    if (n.type === "Literal" && typeof n.value === "string" && !["ImportDeclaration", "ExportNamedDeclaration"].includes(p.type)) {
      if (p.type === "MemberExpression" && p.property === n && bezeichner[n.value]) return; // siehe unten
      const neu = tabelle[n.value]; if (neu !== undefined && neu !== n.value) E.push([n.start, n.end, JSON.stringify(neu)]);
    } else if (n.type === "TemplateLiteral") {
      const neu = tabelle[n.quasis.map(q => q.value.cooked).join("{}")]; if (neu === undefined) return;
      const T = neu.split("{}"); if (T.length !== n.quasis.length) throw new Error(`Platzhalter passen nicht: ${neu}`);
      n.quasis.forEach((q, i) => { if (T[i] !== q.value.cooked) E.push([q.start, q.end, roh(T[i]).replace(/\n/g, "\\n")]); });
    }
    if (n.type === "Property" && !n.computed && !n.shorthand && n.key.type === "Identifier" && bezeichner[n.key.name]) E.push([n.key.start, n.key.end, JSON.stringify(bezeichner[n.key.name])]);
    if (n.type === "Property" && !n.computed && n.key.type === "Literal") { const neu = bezeichner[n.key.value] ?? tabelle[n.key.value]; if (neu) E.push([n.key.start, n.key.end, JSON.stringify(neu)]); }
    if (n.type === "MemberExpression" && !n.computed && bezeichner[n.property.name]) E.push([n.property.start, n.property.end, bezeichner[n.property.name]]);
    if (n.type === "MemberExpression" && n.computed && n.property.type === "Literal" && bezeichner[n.property.value]) E.push([n.property.start, n.property.end, JSON.stringify(bezeichner[n.property.value])]);
  });
  E.sort((a, b) => b[0] - a[0]); for (const [a, b, neu] of E) quelle = quelle.slice(0, a) + neu + quelle.slice(b);
  return quelle;
}

export async function bauen(sprache, ziel) {
  const d = sprache === "en" ? null : JSON.parse(fs.readFileSync(path.join(HIER, "../languages", sprache + ".json"), "utf8"));
  return esbuild.build({ entryPoints: [path.join(HIER, "buero.js")], bundle: true, minify: true, outfile: ziel, logLevel: "warning", plugins: d ? [{ name: "sprache", setup(b) {
    b.onLoad({ filter: /\.js$/ }, a => path.dirname(a.path) === HIER ? { contents: uebersetzen(fs.readFileSync(a.path, "utf8"), rein(d.texte, d.dateien[path.basename(a.path)]), rein(d.bezeichner)), loader: "js" } : undefined);
  } }] : [] });
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  await bauen("en", path.join(HIER, "../dashboard.js")); await bauen("de", path.join(HIER, "../dashboard.de.js")); console.log("dashboard.js und dashboard.de.js gebaut");
}
