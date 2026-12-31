// 3D viewer for the board in board.json (taken from transverter.kicad_pcb). Plain WebGL2, no library.
// Units are mm. World: x right, y up, z toward the rear plate. The top of the board is y = 0.
{
const $ = i => document.getElementById(i), W = 139, H = 146, T = 1.6;
const cv = $('c'), say = s => { $('msg').textContent = s; $('msg').hidden = !s; };
const gl = cv.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: true });
const hex = h => [1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2);

// ---------- geometry builder ----------
const V = [];              // x y z  nx ny nz  r g b  metal part flag  u v
const N = 14;
let cur = { x: 0, y: 0, c: 1, s: 0, id: 0, flag: 0 };
const pt = p => [cur.x + p[0] * cur.c + p[1] * cur.s, p[2], cur.y - p[0] * cur.s + p[1] * cur.c]; // local (x, y, height)
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); };
const vert = (w, n, col, m, uv) => V.push(...w, ...n, ...col, m, cur.id, cur.flag, uv ? uv[0] : -1, uv ? uv[1] : -1);
// Flat quad; `out` is a local point inside the body, so the normal faces away from it.
const quad = (a, b, c, d, inside, col, m, uv) => {
  const q = [a, b, c, d].map(pt); let n = norm(cross(sub(q[1], q[0]), sub(q[3], q[0])));
  if (dot(n, sub(q[0], pt(inside))) < 0) n = n.map(v => -v);
  for (const i of [0, 1, 2, 0, 2, 3]) vert(q[i], n, col, m, uv && uv[i]);
};
const box = (x0, y0, x1, y1, h0, h1, color, m = 0, ch = 0) => {
  const col = hex(color), mid = [(x0 + x1) / 2, (y0 + y1) / 2, (h0 + h1) / 2], k = h1 - ch;
  const lo = [[x0, y0, h0], [x1, y0, h0], [x1, y1, h0], [x0, y1, h0]], hi = lo.map(p => [p[0], p[1], k]);
  const tp = [[x0 + ch, y0 + ch, h1], [x1 - ch, y0 + ch, h1], [x1 - ch, y1 - ch, h1], [x0 + ch, y1 - ch, h1]];
  for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; quad(lo[i], lo[j], hi[j], hi[i], mid, col, m); if (ch) quad(hi[i], hi[j], tp[j], tp[i], mid, col, m); }
  quad(...tp, mid, col, m); quad(...lo, mid, col, m);
};
// Round bar along a list of local points; caps at both ends.
const bar = (ps, r, color, m = 0, seg = 16, r2 = r) => {
  const col = hex(color), w = ps.map(pt), rings = []; let up = null;
  w.forEach((p, i) => {
    const d = norm(sub(w[Math.min(i + 1, w.length - 1)], w[Math.max(i - 1, 0)]));
    if (!up) up = Math.abs(d[1]) > .9 ? [1, 0, 0] : [0, 1, 0];
    const a = norm(cross(d, up)), b = cross(a, d); up = b;
    const rr = i ? r2 : r;
    rings.push(Array.from({ length: seg + 1 }, (_, k) => { const t = k / seg * 2 * Math.PI, n = a.map((v, j) => v * Math.cos(t) + b[j] * Math.sin(t)); return [p.map((v, j) => v + n[j] * rr), n]; }));
  });
  for (let i = 0; i + 1 < rings.length; i++) for (let k = 0; k < seg; k++)
    for (const [r, c] of [[i, k], [i, k + 1], [i + 1, k + 1], [i, k], [i + 1, k + 1], [i + 1, k]]) vert(...rings[r][c], col, m);
  [[0, 1], [w.length - 1, w.length - 2]].forEach(([e, f]) => { const n = norm(sub(w[e], w[f])); for (let k = 0; k < seg; k++) { vert(w[e], n, col, m); vert(rings[e][k][0], n, col, m); vert(rings[e][k + 1][0], n, col, m); } });
};
const can = (x, y, h0, h1, r, color, m, seg = 28) => bar([[x, y, h0], [x, y, h1]], r, color, m, seg);

// Printed names go in one small texture.
const LAB = 1024, lc = document.createElement('canvas'); lc.width = lc.height = LAB;
const lx = lc.getContext('2d'); let ly = 4; const seen = {};
lx.fillStyle = '#fff'; lx.textBaseline = 'middle'; lx.textAlign = 'center';
const label = (s, cx, cy, h, wid, turn, ink = '#e9e9e4') => {
  let e = seen[s];
  if (!e) { lx.font = '600 30px Barlow,Arial,sans-serif'; const w = Math.min(LAB - 24, Math.ceil(lx.measureText(s).width) + 8); lx.fillText(s, w / 2 + 6, ly + 20, w - 6); e = seen[s] = [w + 12, ly]; ly += 48; }
  const hh = wid * 40 / e[0] / 2, c = Math.cos(turn * Math.PI / 180), n = Math.sin(turn * Math.PI / 180);
  const P = (u, v) => [cx + u * c - v * n, cy + u * n + v * c, h];
  const a = wid / 2, U = e[0] / LAB, v0 = e[1] / LAB, v1 = (e[1] + 40) / LAB;
  quad(P(-a, -hh), P(a, -hh), P(a, hh), P(-a, hh), [cx, cy, h - 1], hex(ink), 0, [[0, v0], [U, v0], [U, v1], [0, v1]]);
};

// ---------- part bodies, by footprint ----------
const TIN = '#d3d6d8', BLK = '#25272a', CU = '#c0662c', BR = '#b87333', GOLD = '#d9b64a', ALU = '#aeb4b9';
const legs = (pads, bx, by, h) => pads.forEach(([, x, y, w, l, th]) => {   // gull-wing legs from the body edge to the pad
  if (th) return;
  const alongX = Math.abs(x) - bx > Math.abs(y) - by, s = Math.sign(alongX ? x : y), e = alongX ? bx : by, p = alongX ? x : y, c = alongX ? y : x, t = Math.min(alongX ? l : w, 1.4) * .36, o = p + s * .3;
  const f = (a, b, h0, h1) => { const lo = Math.min(a, b), hi = Math.max(a, b); alongX ? box(lo, c - t, hi, c + t, h0, h1, TIN, 1) : box(c - t, lo, c + t, hi, h0, h1, TIN, 1); };
  f(s * (e - .1), o, 0, .16); f(s * (e - .1), s * (e + .16), 0, h);
});
const chip = (w, l, h, body, end = .4) => { box(-w / 2 + end, -l / 2, w / 2 - end, l / 2, .04, h, body, 0, .04); for (const s of [-1, 1]) box(Math.min(s * w / 2, s * (w / 2 - end)), -l / 2 - .02, Math.max(s * w / 2, s * (w / 2 - end)), l / 2 + .02, 0, h + .02, TIN, 1, .05); };
const ic = (p, bx, by, h, name) => { box(-bx, -by, bx, by, .12, h, BLK, 0, .12); legs(p[6], bx, by, h * .5); if (name) label(name, 0, 0, h + .02, Math.min(by * 1.75, name.length * 1.1), 90); can(-bx + .5, -by + .5, h - .01, h + .015, .22, '#55585c', 0, 10); };
const coil = (inD, wire, len, turns, half) => {     // wound along local x, legs down to the two pads
  const r = (inD + wire) / 2, up = r + wire / 2 + .4, a = len - wire, ps = [[-half, 0, .1], [-half, 0, up - r]], n = turns * 22;
  ps[1] = [-half, 0, Math.max(.3, up - r)];
  for (let i = 0; i <= n; i++) { const t = i / 22 * 2 * Math.PI; ps.push([-a / 2 + a * i / n, Math.sin(t) * r, up - Math.cos(t) * r]); }
  ps.push([half, 0, Math.max(.3, up - r)], [half, 0, .1]); bar(ps, wire / 2, CU, 1, 10);
};
const header = (n) => { for (let i = 0; i < n; i++) { box(-1.2, i * 2.54 - 1.2, 1.2, i * 2.54 + 1.2, 0, 2.5, BLK, 0, .25); box(-.32, i * 2.54 - .32, .32, i * 2.54 + .32, 2.5, 8.5, GOLD, 1, .1); } };
const flatTO = (p, name) => {         // TO-220 lying in its window, tab face below the board
  const b = -T - 1.63; box(-2.46, -19.46, 7.54, -4.5, b, b + 1.3, ALU, 1); can(2.54, -16.66, b + 1.28, b + 1.33, 1.85, '#1c1d1f', 0, 20);
  box(-2.46, -13.06, 7.54, -4.4, b + 1.3, b + 4.5, BLK, 0, .25); label(name, 2.54, -8.7, b + 4.52, 7, 180);
  p[6].forEach(q => { box(q[1] - .4, -4.5, q[1] + .4, -2.6, b + 2.4, b + 2.9, TIN, 1); bar([[q[1], -2.7, b + 2.65], [q[1], -1, .7], [q[1], 0, .5], [q[1], 0, -T]], .36, TIN, 1, 8); });
};
const elco = (x, r, h, name) => { can(x, 0, .1, h - .3, r, '#2b3a55', 0, 36); can(x, 0, h - .35, h, r - .35, ALU, 1, 36); label(name, x, 0, h + .02, r * 1.5, 0, '#30343a'); };
const B = {
  'R_0805': () => { chip(2, 1.25, .5, '#1f2124', .35); }, 'C_0805': () => chip(2, 1.25, 1, '#b39468', .4), 'L_0805': () => chip(2, 1.2, 1.1, '#6e7276', .4),
  'C_1206': () => chip(3.2, 1.6, 1.6, '#a88a5e', .5), 'R_1206': () => chip(3.2, 1.6, .55, '#1f2124', .45), 'Fuse_1206': () => chip(3.2, 1.6, .7, '#e9e6d8', .5),
  'L_1210': () => chip(3.2, 2.5, 2.2, '#44474a', .5), 'R_2512': p => { chip(6.3, 3.2, .7, '#1f2124', .8); label('R002', 0, 0, .73, 3, 0); }, 'C_1111': () => chip(2.8, 2.8, 2.3, '#eceadf', .4),
  'C_Trimmer': () => { box(-2, -1.8, 2, 1.8, .05, 1.7, '#e8e2d2', 0, .2); for (const s of [-1, 1]) box(s * 2.5 - .6, -.7, s * 2.5 + .6, .7, 0, .3, TIN, 1); can(0, 0, 1.6, 2.6, 1.5, ALU, 1); box(-1.1, -.25, 1.1, .25, 2.58, 2.63, '#3a3c3f'); },
  'SOT-23': p => ic(p, .65, 1.45, 1.05), 'SOT-89': p => { box(-1.25, -2.25, 1.25, 2.25, .1, 1.5, BLK, 0, .12); legs(p[6].filter(q => q[1] < 0), 1.25, 2.25, .5); box(1.2, -.85, 2.1, .85, 0, .4, TIN, 1); },
  'SOIC-8': p => ic(p, 1.95, 2.45, 1.6, p[1]), 'SOIC-14': p => ic(p, 1.95, 4.32, 1.6, p[1]), 'MSOP-10': p => ic(p, 1.5, 1.5, 1, p[1]),
  'D_SOD-123': p => { box(-1.35, -.8, 1.35, .8, .1, 1.1, BLK, 0, .1); box(-1, -.8, -.7, .8, 1.09, 1.12, '#d9d9d2'); legs(p[6], 1.35, .8, .5); },
  'D_SMA': p => { box(-2.15, -1.3, 2.15, 1.3, .1, 2.2, BLK, 0, .2); box(-1.7, -1.1, -1.2, 1.1, 2.19, 2.22, '#d9d9d2'); legs(p[6], 2.15, 1.3, 1); },
  'D_SMC': p => { box(-3.4, -2.95, 3.4, 2.95, .1, 2.4, BLK, 0, .25); box(-2.8, -2.6, -2, 2.6, 2.39, 2.42, '#d9d9d2'); legs(p[6], 3.4, 2.95, 1); },
  'Mini-Circuits_CD636': p => { box(-2.8, -3.94, 2.8, 3.94, .1, 1.3, '#cfc9b8'); box(-2.6, -3.75, 2.6, 3.75, 1.3, 4.1, '#e6e2d6', 0, .3); p[6].forEach(q => box(q[1] - .75, q[2] - .4, q[1] + .75, q[2] + .4, 0, .2, TIN, 1)); label('ADE-1+', 0, 0, 4.12, 5.4, 90, '#2a2b2c'); },
  'Relay_DPDT_Omron_G6K': p => { box(-3.25, -5, 3.25, 5, .3, 5.2, '#ecebe3', 0, .25); legs(p[6], 3.25, 5, 1.2); label('G6K-2F-Y', 0, 0, 5.22, 7, 90, '#2a2b2c'); },
  'Relay_DPDT_Omron_G2RL': () => { box(-2.5, -2.3, 10, 26.5, .3, 16, '#e9b83a', 0, .4); label('G2RL-2  12 V DC', 3.75, 12, 16.02, 19, 90, '#2a2b2c'); },
  'AirCoil_39nH': () => coil(5, .8, 5, 3, 2.5), 'AirCoil_60nH': () => coil(6, 1.2, 10, 4, 4.5),
  'TO-220-3_InWindow': p => flatTO(p, p[1].split('/')[0]), 'TO-220-2_InWindow': p => flatTO(p, '85 °C'),
  'Fuseholder_Blade': () => { box(-5.35, -1.75, 14.55, 4.15, .1, 9, '#30343a', 0, .4); box(-4.4, -.9, 13.6, 3.3, 9, 16.5, '#5d8fd0', 0, .6); label('15', 4.6, 1.2, 16.52, 4.5, 0, '#ffffff'); },
  'CP_Radial_D6.3': p => elco(1.25, 3.15, 11.2, p[1].split(' ')[0]), 'CP_Radial_D12.5': p => elco(2.5, 6.25, 20, '1000 µF 25 V'),
  'PinHeader_1x02': () => header(2), 'PinHeader_1x04': () => header(4),
  'Molex_KK': p => { const n = p[6].length, e = (n - 1) * 2.54 + 1.27; box(-1.27, -2.92, e, 2.88, 0, 3.2, '#f1f1ec', 0, .15); box(-1.27, 1.9, e, 2.88, 3.2, 9, '#f1f1ec', 0, .15); for (let i = 0; i < n; i++) box(i * 2.54 - .32, -.32, i * 2.54 + .32, .32, 3.2, 11, TIN, 1, .1); },
  'LED_D3.0': p => { const c = /red/.test(p[1]) ? '#e02a1c' : '#28b44a'; for (const x of [0, 2.54]) bar([[x, 0, -T], [x, 0, 3.1], [x, .4, 3.5], [x, 2.2, 3.5]], .28, TIN, 1, 8); bar([[1.27, 1.27, 3.5], [1.27, 2.3, 3.5]], 1.9, c, 0, 24); bar([[1.27, 2.2, 3.5], [1.27, 5.4, 3.5], [1.27, 6.1, 3.5], [1.27, 6.57, 3.5]], 1.5, c, 0, 24); },
  'Potentiometer': () => { box(-7.3, -2.41, 2.22, 2.42, .1, 10.1, '#2f62b0', 0, .15); can(1, 1, 10.05, 11.4, 1.1, GOLD, 1, 18); box(.05, .8, 1.95, 1.2, 11.38, 11.43, '#5a4a1c'); label('3296W', -3, 0, 10.12, 4.5, 0); },
  'SMA_Amphenol': () => { const k = -T / 2; box(2.64, -4.75, 4.34, 4.75, k - 3.95, k + 3.95, GOLD, 1, .2); bar([[4.3, 0, k], [13.9, 0, k]], 3.1, GOLD, 1, 28); for (let i = 0; i < 9; i++) bar([[6 + i * .8, 0, k], [6.35 + i * .8, 0, k]], 3.25, GOLD, 1, 28); bar([[13.9, 0, k], [13.95, 0, k]], 2.3, '#eeeae0', 0, 24); bar([[13.9, 0, k], [14, 0, k]], .65, GOLD, 1, 12); for (const y of [-4.1, 4.1]) { box(-1.4, y - .55, 2.7, y + .55, 0, .9, GOLD, 1); box(-1.4, y - .55, 2.7, y + .55, -T - .9, -T, GOLD, 1); } box(-.7, -.35, 2.7, .35, 0, .35, GOLD, 1); },
  'RCA_SameSky': () => { box(-5.5, -.6, 5.5, 5.8, .1, 11.5, BLK, 0, .3); bar([[0, -.6, 6.5], [0, -8.7, 6.5]], 4.15, '#caa24a', 1, 32); bar([[0, -8.7, 6.5], [0, -8.75, 6.5]], 3.1, '#18191b', 0, 28); bar([[0, -8.7, 6.5], [0, -8.8, 6.5]], 1.6, '#e9d9a0', 0, 18); },
  'XIAO': p => { box(-8.9, -10.5, 8.9, 10.5, .1, 1.3, '#22262b', 0, .1); for (const q of p[6]) box(Math.sign(q[1]) * 7.6 - .9, q[2] - .8, Math.sign(q[1]) * 7.6 + 1.4, q[2] + .8, .02, 1.36, GOLD, 1, .2); box(-4.47, -12.05, 4.47, -4.7, 1.3, 4.5, TIN, 1, .5); box(-6, -2.8, 6, 7.4, 1.3, 3.2, TIN, 1, .2); label('XIAO ESP32S3', 0, 2.3, 3.22, 10.5, 0, '#2a2b2c'); can(-4.85, 8.86, 1.3, 2.3, .9, GOLD, 1, 16); },
  'SW_Toggle': p => { p[6].filter(q => q[0]).forEach(q => bar([[q[1], 0, -T], [q[1], 0, 5.8], [q[1], -1.2, 5.8]], .55, TIN, 1, 8)); box(-6.5, -13.8, 6.5, -1, .1, 11.2, '#27466e', 0, .3); bar([[0, -13.8, 5.8], [0, -22.7, 5.8]], 3.1, TIN, 1, 28); bar([[0, -22, 5.8], [0, -32, 7.6]], 1.1, TIN, 1, 18, 1.5); },
  'Powerpole': () => { for (const [x, c] of [[3.95, '#c4271b'], [-3.95, '#222326']]) { box(x - 3.9, -28.6, x + 3.9, -4, .6, 8.5, c, 0, .3); box(x - 2.8, -28.66, x + 2.8, -28.55, 2.2, 7.6, '#0c0c0d'); box(x - 2.3, -28.75, x + 2.3, -28.6, 4, 5.4, TIN, 1); box(x - 1.4, -4.2, x + 1.4, .9, 2.8, 4, TIN, 1); box(x - .8, -1.8, x + .8, 1.8, -T, 3.9, TIN, 1); } },
  'SO239_WireBraid': () => { bar([[0, 0, -T], [0, 0, 8], [0, -1, 11.4], [0, -3.4, 13.5], [0, -5.5, 13.9], [0, -11.5, 13.9]], 1.03, CU, 1); can(0, 0, .05, .9, 2.3, TIN, 1, 24);
    const ps = [[-18.5, 8.2], [-18.5, 3.2], [-17.6, 1.3], [-15.6, .15], [-6.8, .15]];   // tinned braid: from under the flange nut to its pad
    for (const x of [-9.1, 9.1]) { for (let i = 0; i + 1 < ps.length; i++) { const [y0, h0] = ps[i], [y1, h1] = ps[i + 1], l = Math.hypot(y1 - y0, h1 - h0), ny = -(h1 - h0) / l, nh = (y1 - y0) / l, mid = [x, (y0 + y1) / 2 + ny * .5, (h0 + h1) / 2 + nh * .5];
      for (const d of [0, 1]) quad([x - 3.2, y0 + ny * d, h0 + nh * d], [x + 3.2, y0 + ny * d, h0 + nh * d], [x + 3.2, y1 + ny * d, h1 + nh * d], [x - 3.2, y1 + ny * d, h1 + nh * d], mid, hex('#b9bcbe'), 1);
      for (const s of [-3.2, 3.2]) quad([x + s, y0, h0], [x + s, y0 + ny, h0 + nh], [x + s, y1 + ny, h1 + nh], [x + s, y1, h1], mid, hex('#b9bcbe'), 1); }
      box(x - 3.4, -14.6, x + 3.4, -6.6, .05, .5, TIN, 1, .2); } },
  'RA_H2M': p => { const b = -T - .1, t = b + 9.9; box(-33.5, -19.1, 33.5, -1.1, b, b + 2.6, '#c9a27a', 1, .1); for (const x of [-30, 30]) { can(x, -10.1, b + 2.6, b + 4.6, 2.8, TIN, 1, 24); can(x, -10.1, b + 4.55, b + 4.63, 1.3, '#303235', 0, 6); } box(-24.9, -19.4, 24.9, 0, b + 2.6, t, '#2b2c2e', 0, .5); label('RA80H1415M1', 0, -11.3, t + .02, 27, 0); label('144-148 MHz  80 W', 0, -6.2, t + .02, 24, 0); for (const x of [-21, -16.5, 10.5, 22.5]) box(x - .4, -.1, x + .4, 7.6, .02, .3, TIN, 1); },
  'Coupler': () => 0,
};
const NAMES = [[/^R_|^Potent/, 'Resistor'], [/Trimmer/, 'Trimmer capacitor'], [/^C_|^CP_/, 'Capacitor'], [/^L_/, 'Inductor'], [/^AirCoil/, 'Hand-wound air coil'], [/^D_/, 'Diode'], [/^SOT-89/, 'RF amplifier'], [/^SOT-23/, 'Transistor or diode'], [/^Relay/, 'Relay'], [/RA_H2M/, 'RF power module, bolted to the heatsink through the board'], [/CD636/, 'Mixer'], [/^LED/, 'Front-panel light'], [/^Fuse/, 'Fuse'], [/InWindow/, 'Bolted to the heatsink through its window'], [/^SMA/, 'Edge SMA jack'], [/^RCA/, 'RCA jack'], [/XIAO/, 'Wi-Fi monitor, soldered flat'], [/^Powerpole/, 'Power input. This footprint is provisional'], [/SO239/, 'Wire and two ground braids to the antenna jack, which mounts on the rear plate'], [/Coupler/, 'Printed in copper, so there is no part to fit'], [/^SW_/, 'Front-panel switch'], [/PinHeader/, 'Pin header'], [/Molex/, 'Fan plug'], [/^SOIC|^MSOP/, 'Chip']];

// ---------- small matrix kit ----------
const mul = (a, b) => { const o = Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
const look = (e, t, u) => { const z = norm(sub(e, t)), x = norm(cross(u, z)), y = cross(z, x); return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1]; };
const persp = (f, a, n, r) => { const t = 1 / Math.tan(f / 2); return [t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (r + n) / (n - r), -1, 0, 0, 2 * r * n / (n - r), 0]; };
const ortho = (s, n, f) => [1 / s, 0, 0, 0, 0, 1 / s, 0, 0, 0, 0, -2 / (f - n), 0, 0, 0, -(f + n) / (f - n), 1];

const start = d => {
  // ---------- layer pictures, drawn from the real copper ----------
  const small = Math.min(innerWidth, innerHeight) < 600, big = Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE), 4096);
  const path = (g, p, close) => { p.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); if (close) g.closePath(); };
  const picture = (name, size) => {
    const c = document.createElement('canvas'); c.height = size; c.width = Math.round(size * W / H);
    const g = c.getContext('2d'), k = size / H, outer = name === 'F.Cu' || name === 'B.Cu', F = name === 'F.Cu', side = F ? 'F' : 'B';
    g.scale(c.width / W, k); g.lineCap = g.lineJoin = 'round';
    g.beginPath(); d.loops.forEach(l => path(g, l, true)); g.fillStyle = outer ? '#07301d' : '#8f8250'; g.fill('evenodd');
    g.globalCompositeOperation = 'source-atop';
    const cu = outer ? '#14593a' : '#cf7a3e', tin = '#c3c7c7';
    const L = d.layers[name]; g.fillStyle = g.strokeStyle = cu; g.lineWidth = .025;
    for (const q of L.p) { let x = 0, y = 0; g.beginPath(); for (let i = 0; i < q.length; i += 2) { x += q[i]; y += q[i + 1]; i ? g.lineTo(x / 100, y / 100) : g.moveTo(x / 100, y / 100); } g.closePath(); g.fill(); g.stroke(); }
    for (const [a, b, e, f, w] of L.s) { g.lineWidth = w; g.beginPath(); g.moveTo(a, b); g.lineTo(e, f); g.stroke(); }
    const dot = (x, y, r) => { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); };
    for (const [x, y, s] of d.vias) dot(x, y, s / 2);
    const pad = ([x, y, a, sh, w, h, rr, , , , ex], grow = 0) => {
      g.save(); g.translate(x, y); ex.forEach(p => { g.beginPath(); path(g, p, true); g.fill(); }); g.rotate(-a * Math.PI / 180); w += grow; h += grow; g.beginPath();
      const r = sh === 'circle' || sh === 'oval' ? Math.min(w, h) / 2 : sh === 'roundrect' ? rr * Math.min(w, h) : 0; g.roundRect(-w / 2, -h / 2, w, h, r); g.fill(); g.restore();
    };
    if (outer) {
      if (F) { g.strokeStyle = tin; g.lineJoin = g.lineCap = 'butt'; g.lineJoin = 'miter'; for (const [q, w] of d.bare) { g.lineWidth = w; g.beginPath(); path(g, q); g.stroke(); } g.lineCap = g.lineJoin = 'round'; }   // bare ground strips for the shield walls
      g.fillStyle = '#062b1a'; for (const [x, y, , r] of d.vias) dot(x, y, r / 2);
      for (const p of d.pads) if (p[9].includes(side)) { g.fillStyle = cu; pad(p); if (p[8].includes(side)) { g.fillStyle = tin; pad(p); } }
      if (F) {
        g.strokeStyle = g.fillStyle = '#f0f0ea';
        for (const [q, w, f] of d.silk) { g.lineWidth = Math.max(w, .12); g.beginPath(); path(g, q); if (f) g.fill(); g.stroke(); }
        g.textAlign = 'center'; g.textBaseline = 'middle';
        for (const [s, x, y, a, h] of d.text) { g.save(); g.translate(x, y); g.rotate(-a * Math.PI / 180); g.scale(.05, .05); g.font = `500 ${h * 1.35 / .05}px Barlow,Arial,sans-serif`; g.fillText(s, 0, 0); g.restore(); }
        g.fillStyle = tin; for (const p of d.pads) if (p[8].includes('F')) pad(p, -.02);   // no ink on solder
      }
    } else { g.fillStyle = cu; for (const p of d.pads) if (p[7].length && !p[11]) dot(p[0], p[1], Math.max(...p[7]) / 2 + .25); g.fillStyle = '#4b2c16'; for (const [x, y, , r] of d.vias) dot(x, y, r / 2); }
    g.globalCompositeOperation = 'destination-out';
    for (const p of d.pads) if (p[7].length) pad([p[0], p[1], p[2], 'oval', p[7][0], p[7][1], 0, 0, 0, 0, []]);
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.SRGB8_ALPHA8, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE);
    const an = gl.getExtension('EXT_texture_filter_anisotropic'); if (an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 8);
    c.width = c.height = 0; return t;
  };

  // ---------- bodies ----------
  const X0 = -W / 2, Z0 = -H / 2, boxes = [], kinds = Object.keys(B).sort((a, b) => b.length - a.length), missing = [];
  d.parts.forEach((p, i) => {
    const a = p[5] * Math.PI / 180, fp = p[2].split(':')[1], k = kinds.find(k => fp.startsWith(k)), from = V.length;
    cur = { x: p[3] + X0, y: p[4] + Z0, c: Math.cos(a), s: Math.sin(a), id: i + 1, flag: 0 };
    if (k) B[k](p); else missing.push(fp);
    const b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9];
    for (let v = from; v < V.length; v += N) for (let j = 0; j < 3; j++) { b[j] = Math.min(b[j], V[v + j]); b[j + 3] = Math.max(b[j + 3], V[v + j]); }
    boxes.push({ b, from, to: V.length });
    // Solder and pin ends under the board stay with the bottom layer.
    cur.flag = 1; for (const q of p[6]) if (q[5] && q[0]) { const r = Math.min(q[3], q[4]) / 2 * .8; bar([[q[1], q[2], -T], [q[1], q[2], -T - 1]], r, TIN, 1, 10, r * .35); }
  });
  window.boardBodies = { missing, boxes, V, N };
  const canFrom = V.length / N; cur = { x: 0, y: 0, c: 1, s: 0, id: 0, flag: 0 };
  { const [a, b, e, f] = d.shield, x0 = a + X0, x1 = e + X0, y0 = b + Z0, y1 = f + Z0, c = '#c98652', w = .8;   // walls and lid cut from copper-clad board
    box(x0 - w, y0 - w, x1 + w, y0 + w, 0, 15, c, 1); box(x0 - w, y1 - w, x1 + w, y1 + w, 0, 15, c, 1); box(x0 - w, y0, x0 + w, y1, 0, 15, c, 1); box(x1 - w, y0, x1 + w, y1, 0, 15, c, 1); box(x0 - w, y0 - w, x1 + w, y1 + w, 15, 16.6, c, 1);
    for (const p of d.parts) if (/Trimmer/.test(p[2]) && p[3] > a && p[3] < e && p[4] > b && p[4] < f) can(p[3] + X0, p[4] + Z0, 16.58, 16.63, 2.5, '#1b1c1e', 0, 24); }
  const count = V.length / N, data = new Float32Array(V);

  // Edges of the board and its windows, 0 to -1 high, stretched per sheet. Then one flat face.
  const E = [];
  d.loops.forEach((l, n) => l.forEach((p, i) => { const q = l[(i + 1) % l.length], a = [p[0] + X0, p[1] + Z0], b = [q[0] + X0, q[1] + Z0], m = norm([b[1] - a[1], 0, a[0] - b[0]]), c = l.reduce((s, v) => [s[0] + v[0] / l.length, s[1] + v[1] / l.length], [0, 0]), sgn = (m[0] * (a[0] - c[0] - X0) + m[2] * (a[1] - c[1] - Z0) > 0 ? 1 : -1) * (n ? -1 : 1), k = m.map(v => v * sgn); for (const [w, y] of [[a, 0], [b, 0], [b, -1], [a, 0], [b, -1], [a, -1]]) E.push(w[0], y, w[1], ...k, 0, 0); }));
  const wallN = E.length / 8;
  for (const [u, v] of [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]) E.push(X0 + u * W, 0, Z0 + v * H, 0, 1, 0, u, v);

  // ---------- shaders ----------
  const LIT = `uniform vec3 eye,sun;uniform mat4 lm;uniform highp sampler2DShadow sh;out vec4 o;
  float shade(vec3 p,vec3 n){vec4 q=lm*vec4(p+n*.25,1.);vec3 c=q.xyz*.5+.5;if(any(greaterThan(abs(c-.5),vec3(.5))))return 1.;float s=0.;for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)s+=texture(sh,vec3(c.xy+vec2(x,y)/1400.,c.z-.0015));return s/9.;}
  vec3 lit(vec3 c,float m,vec3 p,vec3 n,float gloss){vec3 v=normalize(eye-p),h=normalize(v+sun),r=reflect(-v,n);float nl=max(dot(n,sun),0.)*shade(p,n);
   vec3 amb=mix(vec3(.24,.235,.22),vec3(.50,.52,.55),n.y*.5+.5)+.22*max(dot(n,v),0.);float fr=pow(1.-max(dot(n,v),0.),5.);
   float sky=smoothstep(-.25,.75,r.y)*.75+.18+.35*smoothstep(.35,.5,r.y)*smoothstep(.75,.6,r.y);
   vec3 dif=c*(amb+nl*1.1),met=c*(sky*1.05+nl*.35)+c*pow(max(dot(n,h),0.),60.)*nl*1.6;
   return mix(dif+(gloss*fr*.35+pow(max(dot(n,h),0.),70.)*nl*gloss),met,m);}
  vec3 tone(vec3 c){c=c*(1.+c*.12)/(1.+c*.38);return pow(c*1.12,vec3(1./2.2));}`;
  const prog = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const q = gl.createShader(t); gl.shaderSource(q, '#version 300 es\nprecision highp float;' + s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(q)); gl.attachShader(p, q); } gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p)); const u = {}; return { p, u: n => u[n] ??= gl.getUniformLocation(p, n) }; };
  const PV = `layout(location=0)in vec3 a;layout(location=1)in vec3 an;layout(location=2)in vec3 ac;layout(location=3)in vec3 ai;layout(location=4)in vec2 au;uniform mat4 m;uniform float drop;out vec3 p,n,c;out vec2 uv;flat out vec2 mi;void main(){p=a;p.y-=ai.z*drop;n=an;c=ac;uv=au;mi=ai.xy;gl_Position=m*vec4(p,1.);}`;
  const parts = prog(PV, `in vec3 p,n,c;in vec2 uv;flat in vec2 mi;uniform sampler2D lab;uniform float sel;` + LIT + `void main(){float t=uv.x>=0.?texture(lab,uv).a:1.;if(t<.04)discard;bool hit=sel>0.&&abs(mi.y-sel)<.5;vec3 k=lit(c,mi.x,p,normalize(n),.35);if(hit)k=mix(k,vec3(1.,.42,.08),.55);o=vec4(tone(k),t);}`);
  const partsZ = prog(PV, `in vec2 uv;out vec4 o;void main(){if(uv.x>=0.)discard;o=vec4(1.);}`);
  const SV = `layout(location=0)in vec3 a;layout(location=1)in vec3 an;layout(location=2)in vec2 au;uniform mat4 m;uniform float y0,th;uniform vec3 flip;out vec3 p,n;out vec2 uv;void main(){p=a;p.y=y0+a.y*th;n=an*flip;uv=au;gl_Position=m*vec4(p,1.);}`;
  const sheet = prog(SV, `in vec3 p,n;in vec2 uv;uniform sampler2D tx;uniform float wall,metal;uniform vec4 mark;` + LIT + `void main(){vec4 t=wall>0.?vec4(.42,.38,.2,1.):texture(tx,uv);if(t.a<.5)discard;vec3 k=t.rgb/max(t.a,.01);float s=wall>0.?0.:smoothstep(.3,.5,min(k.r,k.b));float cu=metal*smoothstep(.36,.5,k.r);k=lit(k,max(s*.8,cu*.6),p,normalize(n),wall>0.?0.:.5);if(mark.z>0.&&wall<.5){vec2 q=max(mark.xy-p.xz,p.xz-mark.zw);float e=max(q.x,q.y);if(e>.4&&e<1.)k=vec3(1.,.42,.08);}o=vec4(tone(k),1.);}`);
  const sheetZ = prog(SV, `in vec2 uv;uniform sampler2D tx;uniform float wall;out vec4 o;void main(){if(wall<.5&&texture(tx,uv).a<.5)discard;o=vec4(1.);}`);

  const vao = (arr, spec, stride) => { const v = gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, arr, gl.STATIC_DRAW); let o = 0; spec.forEach((n, i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, stride * 4, o); o += n * 4; }); return v; };
  const vp = vao(data, [3, 3, 3, 3, 2], N), ve = vao(new Float32Array(E), [3, 3, 2], 8);
  const lab = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, lab); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, lc); gl.generateMipmap(gl.TEXTURE_2D); for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE);
  const tex = { 'F.Cu': picture('F.Cu', small ? Math.min(big, 3584) : big), 'B.Cu': picture('B.Cu', Math.min(big, 2560)) };
  const SM = 2048, st = gl.createTexture(), sf = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, st); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, SM, SM);
  for (const [a, b] of [[gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
  gl.bindFramebuffer(gl.FRAMEBUFFER, sf); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, st, 0); gl.drawBuffers([gl.NONE]); gl.bindFramebuffer(gl.FRAMEBUFFER, null);

  // ---------- drawing ----------
  const view = { yaw: -.5, pitch: .8, dist: 300, t: [0, 0, 0] }, st8 = { ex: 0, parts: true, can: false, sel: 0 };
  let dirty = true, relight = true, cam;
  const redraw = l => { dirty = true; if (l) relight = true; };
  const sheets = () => { const g = st8.ex * 36; return st8.ex ? [['F.Cu', 0, .35], ['In1.Cu', -g, .35], ['In2.Cu', -2 * g, .35], ['B.Cu', -3 * g, .35]] : [['F.Cu', 0, T]]; };
  const drawAll = (m, z) => {
    const bot = 3 * 36 * st8.ex, s = z ? sheetZ : sheet;
    const common = P => { gl.useProgram(P.p); gl.uniformMatrix4fv(P.u('m'), false, m); if (!z) { gl.uniformMatrix4fv(P.u('lm'), false, LM); gl.uniform3fv(P.u('eye'), cam.eye); gl.uniform3fv(P.u('sun'), SUN); gl.uniform1i(P.u('sh'), 1); } };
    common(s); gl.bindVertexArray(ve); gl.uniform1i(s.u('tx'), 0); gl.activeTexture(gl.TEXTURE0);
    if (!z) { const b = st8.sel && boxes[st8.sel - 1], p = st8.sel && d.parts[st8.sel - 1]; let k = [0, 0, 0, 0];
      if (b) { const xs = p[6].map(q => { const a = p[5] * Math.PI / 180; return [p[3] + X0 + q[1] * Math.cos(a) + q[2] * Math.sin(a), p[4] + Z0 - q[1] * Math.sin(a) + q[2] * Math.cos(a)]; }); k = [Math.min(...xs.map(v => v[0])) - 1.2, Math.min(...xs.map(v => v[1])) - 1.2, Math.max(...xs.map(v => v[0])) + 1.2, Math.max(...xs.map(v => v[1])) + 1.2]; if (b.b[0] < 1e8) k = [Math.min(k[0], b.b[0]), Math.min(k[1], b.b[2]), Math.max(k[2], b.b[3]), Math.max(k[3], b.b[5])]; }
      st8.mark = k; }
    for (const [name, y, th] of sheets()) {
      tex[name] ??= picture(name, 2048); const one = !st8.ex, f = (y, t, up, wall, a, n) => { gl.uniform1f(s.u('y0'), y); gl.uniform1f(s.u('th'), th); gl.uniform1f(s.u('wall'), wall); gl.uniform3f(s.u('flip'), 1, up, 1); if (!z) { gl.uniform1f(s.u('metal'), /In/.test(name) ? 1 : 0); gl.uniform4fv(s.u('mark'), name === 'F.Cu' && up > 0 && st8.sel ? [st8.mark[0], st8.mark[1], st8.mark[2], st8.mark[3]] : [0, 0, 0, 0]); } gl.bindTexture(gl.TEXTURE_2D, tex[t]); gl.drawArrays(gl.TRIANGLES, a, n); };
      f(y, name, 1, 0, wallN, 6); f(y - th, one ? 'B.Cu' : name, -1, 0, wallN, 6); f(y, name, 1, 1, 0, wallN);
    }
    const q = z ? partsZ : parts; common(q); gl.bindVertexArray(vp); gl.bindTexture(gl.TEXTURE_2D, lab); gl.uniform1f(q.u('drop'), st8.ex ? bot - T + .35 : 0);
    if (!z) { gl.uniform1i(q.u('lab'), 0); gl.uniform1f(q.u('sel'), st8.sel); }
    if (!z) { gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA); }
    if (st8.parts) gl.drawArrays(gl.TRIANGLES, 0, canFrom); if (st8.can) gl.drawArrays(gl.TRIANGLES, canFrom, count - canFrom);
    gl.disable(gl.BLEND);
  };
  const SUN = norm([-.45, 1, -.35]), LM = mul(ortho(125, 1, 420), look(SUN.map(v => v * 200), [0, -10, 0], [0, 0, 1]));
  const frame = () => {
    requestAnimationFrame(frame); if (step) step(); if (!dirty) return; dirty = false;
    const r = Math.min(devicePixelRatio || 1, 2), w = Math.round(cv.clientWidth * r), h = Math.round(cv.clientHeight * r); if (!w || !h) return;
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    const cp = Math.cos(view.pitch), eye = [view.t[0] + view.dist * cp * Math.sin(view.yaw), view.t[1] + view.dist * Math.sin(view.pitch), view.t[2] + view.dist * cp * Math.cos(view.yaw)];
    const up = [-Math.sin(view.pitch) * Math.sin(view.yaw), cp, -Math.sin(view.pitch) * Math.cos(view.yaw)];
    cam = { eye, up, m: mul(persp(.6, w / h, view.dist * .05, view.dist + 600), look(eye, view.t, up)) };
    gl.enable(gl.DEPTH_TEST);
    if (relight) { relight = false; gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, null); gl.bindFramebuffer(gl.FRAMEBUFFER, sf); gl.viewport(0, 0, SM, SM); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 2); drawAll(LM, true); gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindFramebuffer(gl.FRAMEBUFFER, null); }
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, st); gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); drawAll(cam.m, false);
  };

  // ---------- moving the camera ----------
  const fit = (w, h) => { const a = cv.clientWidth / cv.clientHeight, t = Math.tan(.3); return Math.max(h / 2 / t, w / 2 / t / a) * 1.08; };
  const VIEWS = {
    '3d': () => ({ yaw: -.45, pitch: .82, dist: fit(212, 192), t: [0, 0, 6] }), top: () => ({ yaw: 0, pitch: 1.5707, dist: fit(156, 172), t: [0, 0, 1] }),
    back: () => ({ yaw: 0, pitch: -1.5707, dist: fit(156, 172), t: [0, 0, 1] }), rf: () => ({ yaw: -.5, pitch: .75, dist: fit(72, 96), t: [-36, 0, 4] }), pa: () => ({ yaw: .45, pitch: .7, dist: fit(92, 98), t: [32, 0, 12] }) };
  const calm = matchMedia('(prefers-reduced-motion:reduce)'); let step = null;
  const fly = to => { if (calm.matches) { Object.assign(view, to); return redraw(); } const a = { ...view, t: [...view.t] }, s = performance.now(); a.yaw = Math.atan2(Math.sin(a.yaw), Math.cos(a.yaw)); step = () => { const k = Math.min(1, (performance.now() - s) / 550), e = 1 - (1 - k) ** 3; for (const n of ['yaw', 'pitch', 'dist']) view[n] = a[n] + (to[n] - a[n]) * e; view.t = a.t.map((v, i) => v + (to.t[i] - v) * e); if (k === 1) step = null; redraw(); }; };
  const press = n => { for (const b of $('views').children) b.setAttribute('aria-pressed', b.dataset.v === n); };
  $('views').onclick = e => { const n = e.target.dataset.v; if (n) { press(n); const v = VIEWS[n](), wide = n === '3d'; if (wide || n === 'back') v.t[1] -= st8.ex * (wide ? 50 : 108); if (wide) v.dist *= 1 + st8.ex * .22; fly(v); } };
  const turn = (dx, dy) => { view.yaw -= dx * .008; view.pitch = Math.max(-1.5707, Math.min(1.5707, view.pitch + dy * .008)); press(''); redraw(); };
  const pan = (dx, dy) => { const k = view.dist * .62 / cv.clientHeight, f = norm(sub(view.t, cam.eye)), r = norm(cross(f, cam.up)); view.t = view.t.map((v, i) => Math.max(-90, Math.min(90, v - r[i] * dx * k + cam.up[i] * dy * k))); press(''); redraw(); };
  const zoom = k => { view.dist = Math.max(14, Math.min(900, view.dist * k)); redraw(); };
  const P = new Map(); let moved = 0, gap = 0, mid;
  const two = () => { const [a, b] = [...P.values()]; return [Math.hypot(a[0] - b[0], a[1] - b[1]), [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]]; };
  cv.onpointerdown = e => { cv.setPointerCapture(e.pointerId); if (!P.size) moved = 0; P.set(e.pointerId, [e.clientX, e.clientY]); step = null; if (P.size === 2) { [gap, mid] = two(); moved = 99; } };
  cv.onpointermove = e => { const o = P.get(e.pointerId); if (!o) return; const dx = e.clientX - o[0], dy = e.clientY - o[1]; moved += Math.abs(dx) + Math.abs(dy); P.set(e.pointerId, [e.clientX, e.clientY]); if (P.size === 2) { const [g, m] = two(); zoom(gap / Math.max(g, 1)); pan(m[0] - mid[0], m[1] - mid[1]); gap = g; mid = m; } else if (P.size === 1 && moved > 5) e.shiftKey || e.buttons & 6 ? pan(dx, dy) : turn(dx, dy); };
  cv.onpointerup = e => { if (P.delete(e.pointerId) && moved <= 5 && e.button === 0) tap(e); }; cv.onpointercancel = e => P.delete(e.pointerId);
  cv.oncontextmenu = e => e.preventDefault();
  cv.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(e.deltaY * .0012)); }, { passive: false });
  cv.onkeydown = e => { const k = { ArrowLeft: [-12, 0], ArrowRight: [12, 0], ArrowUp: [0, -12], ArrowDown: [0, 12] }[e.key]; if (k) turn(...k); else if (e.key === '+' || e.key === '=') zoom(.88); else if (e.key === '-') zoom(1.14); else return; e.preventDefault(); };

  // ---------- picking and the card ----------
  const show = i => {
    st8.sel = i; const p = d.parts[i - 1]; $('info').hidden = !p; redraw(); if (!p) return;
    const fp = p[2].split(':')[1], kind = /^SOT-23/.test(fp) ? (/^Q/.test(p[0]) ? 'Transistor' : 'Diode') : /^Potent/.test(fp) ? 'Multi-turn trimmer' : /Trimmer/.test(fp) ? 'Trimmer capacitor' : (NAMES.find(n => n[0].test(fp)) || [0, ''])[1];
    const el = (t, s, c) => { const e = document.createElement(t); e.textContent = s; if (c) e.className = c; return e; }, box = $('t'); box.replaceChildren(el('b', p[0] + '  ' + p[1]), el('p', kind));
    const nets = [...new Set(Object.values(p[7]))].filter(n => !/^unconnected|^Net-/.test(n)).map(n => n.replace(/^\//, '')); if (nets.length) box.append(el('p', 'Nets: ' + nets.join(', '), 'n'));
  };
  const tap = e => {
    const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * 2 - 1, y = 1 - (e.clientY - r.top) / r.height * 2, f = norm(sub(view.t, cam.eye)), s = norm(cross(f, cam.up)), k = Math.tan(.3), a = r.width / r.height;
    const o = cam.eye, v = norm(f.map((q, i) => q + s[i] * x * k * a + cam.up[i] * y * k)); let best = 1e9, hit = 0;
    // The board itself hides what is behind it.
    const plane = o[1] > 0 ? 0 : -T, tb = (plane - o[1]) / v[1];
    if (st8.parts) boxes.forEach((b, i) => {
      let t0 = 0, t1 = 1e9; for (let j = 0; j < 3; j++) { const p = (b.b[j] - .3 - o[j]) / v[j], q = (b.b[j + 3] + .3 - o[j]) / v[j]; t0 = Math.max(t0, Math.min(p, q)); t1 = Math.min(t1, Math.max(p, q)); } if (t0 > t1) return;
      for (let j = b.from; j < b.to; j += N * 3) { const A = V.slice(j, j + 3), e1 = sub(V.slice(j + N, j + N + 3), A), e2 = sub(V.slice(j + 2 * N, j + 2 * N + 3), A), h = cross(v, e2), g = dot(e1, h); if (Math.abs(g) < 1e-9) continue; const q = sub(o, A), u = dot(q, h) / g, c = cross(q, e1), w = dot(v, c) / g, t = dot(e2, c) / g; if (u >= 0 && w >= 0 && u + w <= 1 && t > 0 && t < best) { best = t; hit = i + 1; } }
    });
    const bx = o[0] + v[0] * tb - X0, bz = o[2] + v[2] * tb - Z0, solid = d.loops.reduce((n, l) => { let c = false; l.forEach((p, i) => { const q = l[(i + 1) % l.length]; if ((p[1] > bz) !== (q[1] > bz) && bx < (q[0] - p[0]) * (bz - p[1]) / (q[1] - p[1]) + p[0]) c = !c; }); return n ^ c; }, 0);
    if (solid && tb > 0 && tb < best - 1) hit = 0;
    if (!hit && solid && o[1] > 0) {   // near miss: the closest pad within 1.5 mm
      let n = 1.5; d.parts.forEach((p, i) => { const a = p[5] * Math.PI / 180; for (const q of p[6]) { const g = Math.hypot(p[3] + q[1] * Math.cos(a) + q[2] * Math.sin(a) - bx, p[4] - q[1] * Math.sin(a) + q[2] * Math.cos(a) - bz); if (g < n) { n = g; hit = i + 1; } } }); }
    show(hit);
  };
  $('x').onclick = () => show(0);
  $('q').oninput = () => { const s = $('q').value.trim().toUpperCase(), i = d.parts.findIndex(p => p[0] === s); if (i >= 0) { show(i + 1); const p = d.parts[i]; press(''); fly({ yaw: view.yaw, pitch: Math.max(view.pitch, .8), dist: 95, t: [p[3] + X0, 0, p[4] + Z0] }); } };
  $('refs').append(...d.parts.map(p => { const o = document.createElement('option'); o.value = p[0]; o.label = p[1]; return o; }));
  $('ex').oninput = () => { const was = st8.ex; st8.ex = $('ex').value / 100; view.t[1] += -(st8.ex - was) * 50; view.dist *= (1 + st8.ex * .22) / (1 + was * .22); redraw(true); };
  for (const n of ['parts', 'can']) $(n).onclick = () => { st8[n] = !st8[n]; $(n).setAttribute('aria-pressed', st8[n]); redraw(true); };
  let set = false; new ResizeObserver(() => { if (!set) { Object.assign(view, VIEWS['3d']()); press('3d'); set = true; } redraw(); }).observe(cv);
  say(''); window.boardReady = true; frame();
};
(async () => {
  if (!gl) return say('This browser can’t draw 3D here. Try another browser or device.');
  try {
    const r = await fetch('board.json'); if (!r.ok) throw Error('HTTP ' + r.status);
    const d = await r.json(); try { await Promise.race([document.fonts.load('600 30px Barlow'), new Promise(r => setTimeout(r, 1500))]); } catch { }
    say('Drawing the copper…'); setTimeout(() => { try { start(d); } catch (e) { console.error(e); say('The board could not be drawn: ' + e.message); } }, 30);
  } catch (e) { console.error(e); say('The board data did not load. Reload the page to try again.'); }
})();
}
