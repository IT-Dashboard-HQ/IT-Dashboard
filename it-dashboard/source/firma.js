import { NAME } from "./basis.js";
/* Wer hier arbeitet, wie sie ticken, wie der Tag läuft und wie die Firma wächst. Reine Unterhaltung, kein Agent bekommt davon etwas mit.
   Was echt ist (Vorhaben, Nachrichten, Arbeit, Geräte), kommt aus S und V. Was gespielt ist, steht hier. */
const STAMM = { leiter: "Leo", security: "Sam", compliance: "Connie", network: "Noah", cloud: "Chloe", onprem: "Owen", docs: "Daisy", pc: "Piper" };
let eigen = {}; try { eigen = JSON.parse(document.querySelector("meta[name=namen]").content || "{}"); } catch { }
const NACH = Object.fromEntries(Object.entries(STAMM).map(([k, n]) => [n, eigen[k] || n])), WORT = new RegExp(`(?<![\\p{L}])(${Object.values(STAMM).join("|")})(s?)(?![\\p{L}])`, "gu");
/* Setzt in feste Texte die Namen ein, die der Nutzer vergeben hat. Nie auf Nachrichten oder Protokolle anwenden. */
export const mitNamen = o => typeof o === "string" ? o.replace(WORT, (_, n, s) => NACH[n] + (s ? /[sßxz]$/.test(NACH[n]) ? "’" : "s" : "")) : Array.isArray(o) ? o.map(mitNamen) : o && typeof o === "object" ? Object.fromEntries(Object.entries(o).map(([k, v]) => [k, mitNamen(v)])) : o;
export const stammname = id => STAMM[id];
export const WESEN = mitNamen({
  leiter: { ruf: "Leo", motto: "Listen first, then hand out.", macke: "Sums up everything in five points. Birthday speeches too.", mag: "Chess against himself. He hates losing.", mit: [["docs", "Trusts Daisy more than his calendar."], ["compliance", "Slightly afraid of Connie's red pen."]] },
  security: { ruf: "Sam", motto: "Asking nicely is not logging in.", macke: "Locks his screen whenever he blinks.", mag: "His punching bag and Bruno the bonsai.", mit: [["compliance", "A well-rehearsed team with Connie. She finds the rule, he finds the hole."], ["pc", "Caught Piper sticking up a password three times. She says twice."]] },
  compliance: { ruf: "Connie", motto: "Possible. With one condition.", macke: "Straightens other people's pens.", mag: "Plants. Each one gets exactly 120 millilitres.", mit: [["security", "Sam is the only one who reads her footnotes."], ["onprem", "Designed a form just for Owen's cable box."]] },
  network: { ruf: "Noah", motto: "It's not the network.", macke: "Pings people instead of calling them.", mag: "Foosball and cables, sorted by colour.", mit: [["pc", "Likes playing foosball against Piper best. She's ahead."], ["cloud", "Likes to tell Chloe that her cloud hangs on his cable."]] },
  cloud: { ruf: "Chloe", motto: "Surely someone else can host that.", macke: "Has been waiting for her access since she started. Sitting down.", mag: "Fresh air and everything you don't have to carry.", mit: [["onprem", "Argues with Owen about metal and clouds every day. Then they have lunch together."], ["docs", "Borrows books from Daisy and returns some of them."]] },
  onprem: { ruf: "Owen", motto: "If you can touch it, you can fix it.", macke: "Never throws away a cable. Never.", mag: "The workshop and the Pi. He talks to it.", mit: [["cloud", "Calls Chloe's cloud “somebody else's computer”."], ["network", "Fixes things with Noah that weren't broken."]] },
  docs: { ruf: "Daisy", motto: "If it isn't written down, it didn't happen.", macke: "Takes notes while you talk.", mag: "The wing chair, tea and complete sentences.", mit: [["leiter", "Knows what Leo promised last Tuesday."], ["onprem", "Wrote Owen's manual. He says he doesn't need one."]] },
  pc: { ruf: "Piper", motto: "Have you tried restarting it?", macke: "Tests everything with -WhatIf first. Coffee too.", mag: "Slot machines and keyboards you can hear three rooms away.", mit: [["network", "Owes Noah a foosball rematch. So he says."], ["security", "Practises with Sam how not to write down passwords."]] },
});
export const ruf = id => (WESEN[id] || {}).ruf;
/* „Pia (PC)“: Rufname und Aufgabe zusammen, damit man bei einer Rückfrage weiß, wer da fragt */
export const voll = id => { const r = ruf(id), n = NAME[id] || id; return r && r !== n ? `${r} (${n})` : n; };

/* ---------- Der Tag ---------- */
const PHASEN = [[0, "nacht", "Quiet hours"], [6.5, "morgen", "Everyone arrives"], [9, "runde", "Morning round"], [9.25, "tag", "Office hours"], [12.5, "mittag", "Lunch break"], [13.25, "tag", "Office hours"], [15, "liga", "Foosball match of the day"], [15.4, "tag", "Office hours"], [17.5, "abend", "End of the day"], [22.5, "nacht", "Quiet hours"], [24, "", ""]];
export function phase(d) { const h = d.getHours() + d.getMinutes() / 60, i = PHASEN.findIndex((p, n) => h >= p[0] && h < PHASEN[n + 1][0]), n = PHASEN[i + 1][0] === 24 ? PHASEN[1] : PHASEN[i + 1], uhr = x => `${Math.floor(x)}:${String(Math.round(x % 1 * 60)).padStart(2, "0")}`; return { id: PHASEN[i][1], name: PHASEN[i][2], dann: n[2], um: uhr(n[0]) }; }

/* ---------- Ausbau: wächst nur mit Vorhaben, die ein anderer abgenommen hat ---------- */
export const AUSBAU = mitNamen([
  [0, "Eight desks", "And a printer nobody wants to talk about."], [2, "Coffee bar and foosball", "Ordered in that order."], [4, "Situation table with hologram", "Noah says he needs it for work."], [6, "Your office one floor up", "With an aquarium."], [9, "Games room", "Connie has approved the volume."], [12, "Bell and wall of achievements", "It rings when something is done."],
  [15, "Terrace", "Grill, fairy lights, deck chairs."], [20, "Observatory", "Chloe wants to see where her cloud lives."], [25, "Fire pit", "Stick bread for everyone. Sam brings the extinguisher."], [30, "Greenhouse", "Connie keeps the watering list."], [40, "Solar carport", "Owen reads the meter every day. By hand."], [50, "Pavilion", "For meetings that could have been an email."],
]);
export const STUFEN = [[0, "Garage company"], [4, "IT shack"], [9, "IT house"], [15, "Systems house"], [25, "Data centre with a heart"], [40, "Institution"]];
export const stufe = n => STUFEN.filter(s => s[0] <= n).at(-1)[1];
export const naechster = n => AUSBAU.find(a => a[0] > n);
/* Lehre wie im Handwerk: zählt, bei wie vielen abgenommenen Vorhaben jemand dabei war */
export const rang = n => n >= 15 ? "Veteran" : n >= 8 ? "Expert" : n >= 3 ? "Skilled" : "Apprentice";
const RANGW = { "Veteran": "Veteran⁠", "Expert": "Expert⁠", "Skilled": "Skilled⁠", "Apprentice": "Apprentice" }, FRAU = ["compliance", "cloud", "docs", "pc"];
export const rangVon = (id, n) => FRAU.includes(id) ? RANGW[rang(n)] : rang(n);

/* ---------- Kickerliga: jede Woche neu, für alle Geräte gleich, weil sie nur aus dem Datum gerechnet wird ---------- */
const wuerfel = n => { const v = Math.sin(n * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
const STARK = { pc: 1.25, network: 1.2, onprem: 1.05, cloud: 1, leiter: .95, security: 1.1, docs: .9, compliance: .95 };
export function liga(d, alle) {
  const L = alle.filter(i => WESEN[i]), mo = new Date(d); mo.setHours(0, 0, 0, 0); mo.setDate(mo.getDate() - (mo.getDay() + 6) % 7); const T = Object.fromEntries(L.map(i => [i, 0])), spiele = []; if (L.length < 4) return { tabelle: [], spiele, heute: null };
  for (let tag = 0; tag < 7; tag++) for (const h of [10.5, 15, 18, 20.5]) { const z = new Date(mo); z.setDate(z.getDate() + tag); z.setHours(Math.floor(h), h % 1 * 60); const n = Math.round(z / 36e5), a = L[Math.floor(wuerfel(n) * L.length)], b = L.filter(x => x !== a)[Math.floor(wuerfel(n + .5) * (L.length - 1))], p = STARK[a] / (STARK[a] + STARK[b]), sa = wuerfel(n + .7) < p, v = 5 + Math.floor(wuerfel(n + .9) * 5), s = { zeit: z, a, b, sieger: sa ? a : b, stand: sa ? `10:${v}` : `${v}:10`, aus: z.getTime() + 25 * 6e4 < d.getTime() }; spiele.push(s); if (s.aus) T[s.sieger]++; }
  return { tabelle: L.map(i => [i, T[i]]).sort((x, y) => y[1] - x[1] || L.indexOf(x[0]) - L.indexOf(y[0])), spiele, naechstes: spiele.find(s => !s.aus) };
}

/* ---------- Gespräche. Erste zwei Einträge: wer redet, dann abwechselnd die Sätze ---------- */
export const DIALOGE = mitNamen([
  ["onprem", "cloud", "You know what I like about my server?", "That you have to dust it?", "That it's there when I arrive."],
  ["cloud", "onprem", "In the cloud, everything grows by itself.", "So does the bill.", "That was below the belt."],
  ["onprem", "cloud", "Where is your cloud, actually?", "Everywhere!", "So, in a basement. Just not ours."],
  ["cloud", "onprem", "Are you coming to lunch?", "Didn't you just insult me for twenty minutes?", "Yes. It makes me hungry."],
  ["cloud", "leiter", "Any news about my access?", "It's on the list.", "Which list?", "Daisy's list of things that are on the list."],
  ["security", "pc", "What's this note?", "A shopping list.", "“Summer2026ExclamationMark”?", "I like cooking with spice."],
  ["pc", "security", "I've memorised a long password now.", "Very good. How long?", "So long that I reset it twice a day."],
  ["security", "compliance", "I've found a hole.", "I have the rule for it.", "We're terrible.", "We're thorough."],
  ["compliance", "security", "Your bonsai is leaning by three degrees.", "That's art.", "That's a deviation."],
  ["compliance", "onprem", "What's this cable for?", "It might come in handy.", "How long has it been there?", "Since it might come in handy."],
  ["onprem", "compliance", "Here's the form for the cable box.", "Under “Purpose” you wrote: cables.", "Well, it's true."],
  ["network", "cloud", "Without me your cloud would just be a picture of a cloud.", "A very nice picture.", "With a very nice cable attached."],
  ["network", "pc", "Pong.", "You're standing next to me.", "Four milliseconds. You're slow today."],
  ["pc", "network", "Rematch?", "You already lost yesterday.", "That was a test with -WhatIf."],
  ["network", "onprem", "I've labelled all the cables.", "And what do the labels say?", "“Cable”. Connie asked what it's for."],
  ["onprem", "network", "The switch is humming so happily.", "Switches don't hum.", "Exactly. This one does."],
  ["docs", "leiter", "You said “back in a minute”.", "And?", "That was on Tuesday. I've recorded it."],
  ["leiter", "docs", "Have we decided this before?", "Twice.", "And how?", "Once this way and once the other. The newer one counts."],
  ["docs", "onprem", "Have you read my manual?", "The cover. Very sturdy."],
  ["docs", "cloud", "You still have three books of mine.", "Two.", "Thanks. Then my list is right."],
  ["cloud", "docs", "Do you have something light to read?", "Microsoft's licence terms.", "Something light.", "The short version has 90 pages."],
  ["leiter", "compliance", "Do we really need a condition for this?", "No.", "Oh. Good!", "We need two."],
  ["compliance", "leiter", "Your report has six points.", "Is that bad?", "You once said five at most. Daisy has it."],
  ["leiter", "network", "What is it this time?", "DNS.", "You haven't even looked yet.", "It's always DNS."],
  ["leiter", "pc", "You did test it first?", "Of course.", "Where?", "On mine. It worked there."],
  ["pc", "leiter", "Windows wants to restart.", "Now?", "It didn't ask. It informed."],
  ["security", "network", "What's this device on the network?", "The TV.", "And who is it talking to?", "Everyone. It's lonely."],
  ["security", "cloud", "Where is your data?", "In Europe.", "Where exactly in Europe?", "Very distributed. And very friendly."],
  ["security", "leiter", "It's so quiet in the office.", "Nice.", "Too quiet. I'll check again."],
  ["pc", "docs", "What's the opposite of documented?", "Self-explanatory.", "Ouch."],
  ["docs", "security", "How do you spell your incident from yesterday?", "What incident?", "Thanks. That's exactly how I'll record it."],
  ["compliance", "pc", "This keyboard has 84 decibels.", "Thanks!", "That wasn't a compliment."],
  ["network", "docs", "Can you write down that it wasn't the network?", "That's already on page one.", "Of which report?", "All of them."],
  ["onprem", "leiter", "The Pi is in a good mood today.", "How can you tell?", "It's blinking in rhythm.", "It always blinks in rhythm.", "Exactly. Well-balanced fellow."],
  ["onprem", "pc", "Printers used to print.", "When was that?", "On 12 March 1998. In the morning."],
  ["cloud", "security", "Let me guess: no access.", "Access, yes. Permissions, no.", "That's like a key without a door.", "That's exactly how secure it should be."],
]);
/* Was man bei einer Beschäftigung vor sich hin sagt */
export const SELBST = mitNamen({
  kaffee: { leiter: ["Black. Five sips. Done."], compliance: ["All the cup handles point to the right today. Lovely."], pc: ["Coffee -WhatIf … fine, for real then."], onprem: ["The machine is dripping. I'll take a look."], alle: ["Coffee first, then saving the world.", "Who took the last of the milk?", "A double. It's a Monday at heart."] },
  spielen: { pc: ["High score! Take a picture!"], security: ["The final boss has no two-factor login."], alle: ["One more round. One.", "The machine cheats."] },
  giessen: { compliance: ["120 millilitres. Not a drop more.", "You've grown. I'll record it."], alle: ["Drink up, little one."] },
  lesen: { docs: ["Chapter seven. Something finally happens.", "One comma too many. I won't say a word. Yes, I will."], alle: ["Who writes this stuff?"] },
  werken: { onprem: ["There. That will outlast us.", "One screw left over. As always."], alle: ["What's this lever for?"] },
  boxen: { security: ["And that's for port 23.", "And that's for “Password123”."], alle: ["Ouch."] },
  haengen: { cloud: ["I'm just syncing for a moment.", "Access requested. Waiting in the armchair."], alle: ["Just five minutes."] },
  keller: { onprem: ["Well, little one. Nice and cool in here."], network: ["Blinks like a Christmas tree. Just how I like it."], alle: ["Pleasantly cool in here."] },
  pi: { onprem: ["Good morning, little one. Everything all right?", "42 degrees. That's almost a fever. No, that's normal."], alle: ["So small, and it runs the whole house."] },
  kabel: { network: ["Red, orange, yellow. Who put green next to blue? Oh. That's right.", "Three metres of cable and all is well with the world."], alle: ["Now that's a rainbow."] },
  kugel: { cloud: ["Frankfurt, Dublin, Paris. All close enough.", "My cloud lives in there somewhere."], alle: ["And where are we?"] },
  streife: { security: ["Window shut. Door shut. Piper, your screen!", "Being suspicious doesn't shut the window."], alle: ["Just looking."] },
  darts: { alle: ["Close, but no. Like the cost estimate.", "Bullseye! Did anyone see that?"] },
  essen: { cloud: ["I'll take the buffet. It scales."], onprem: ["Homemade. At least you know what's in it."], alle: ["What's for lunch? Patch day casserole.", "Tastes like the end of the day."] },
  dach: { cloud: ["Up there! Here comes my cloud!"], onprem: ["The grill runs on version 1. Since 1987."], alle: ["Lovely view. Not a ticket in sight."] },
  feuer: { security: ["Fire under control. Extinguisher ready."], onprem: ["Real wood. No update needed."], compliance: ["Two metres to the bench. I measured."], cloud: ["Smoke is just a cloud on premises."], alle: ["My stick bread is still in the test phase.", "Finally a firewall that keeps you warm."] },
  wand: { docs: ["Everything dated. As it should be."], leiter: ["We did all of that."], alle: ["That was a good day."] },
  schlafen: { alle: ["Zzz ...", "Zzz … subnet … zzz", "Zzz … one more condition … zzz"] },
});
export const selbst = (was, id) => { const s = SELBST[was]; if (!s) return null; const L = s[id] && Math.random() < .75 ? s[id] : s.alle || s[id]; return L[Math.random() * L.length | 0]; };
export const DANKE = { leiter: "Thanks, boss. Point one: very kind.", security: "Thanks. The cup has been checked.", compliance: "Thanks! A coaster would have been nice.", network: "Thanks! Arrived in under four milliseconds.", cloud: "Thanks! The first access that came right away.", onprem: "Thanks. Hot and something to hold.", docs: "Thanks. It's been recorded, with the time.", pc: "Thanks! Runs without a restart." };
export const JUBEL = ["Yes!", "Signed off!", "We did it!", "That's how it's done!", "Bravo!", "Another frame!", "It runs!", "Finally!"];
