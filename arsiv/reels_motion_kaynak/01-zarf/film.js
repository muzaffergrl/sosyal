// Zarf açılışı: pure function of time. window.seek(t) paints frame t (see lib/motion.js).
// Timing is in beats (u) on the measured grid: 1 beat = 1 waltz bar = 0.8036 s (beats.json).
// Plan: docs/shotlist.md (approved; price removed, signature ends the film).
// Every screen is a real frame-by-frame phone recording of the product (assets/s/*), 390x844 @2x.
import * as M from './lib/motion.js';

const { W, H, E, prog, lerp, clamp, springU, SPRING, font, layout, fitSize, text, fill, rrect, TS } = M;

const C = { plum: '#2b1526', ivory: '#faf7f0', cream: '#ede5d7', gold: '#d0ae6a', mute: '#5e4f5a', bezel: '#1c1418' };
const DISPLAY = 'Display', UI = 'UI';

// No SFX in this film (owner: real recording only). HITS document the accents for sync checks.
// Cuts nudged onto the measured onsets (sync.py, round 2): a rubato waltz drifts a few ms off the fitted grid.
const CUT = { tap: 1.026, home: 5.035, pages: 7.975 };
const HITS = [
  [CUT.tap, 'tap the seal'], [2, 'seal falls'], [3, 'flap opens / "açılır."'], [CUT.home, 'home'],
  [CUT.pages, 'story page'], [8.667, 'schedule page'], [9.333, 'rsvp page'], [10, 'editor'],
  [11.4, 'tap Yayınla'], [12, 'plum: Kendi isimlerinizle deneyin'], [14, 'signature'],
];

// ---------------------------------------------------------------- phone geometry
const SW = 540, SH = Math.round(540 * 1212 / 560);   // screen 540 x 1169 (recordings are 780x1688)
const BZ = 16;                                         // bezel
const PX = 520, PY = 620;                              // phone centre x, phone top y
const scr = (dx = 0) => ({ x: PX - SW / 2 + dx, y: PY + BZ, w: SW, h: SH });

function phone(ctx, dx, paint) {
  const s = scr(dx);
  ctx.save();
  ctx.shadowColor = 'rgba(43,21,38,0.22)'; ctx.shadowBlur = 70; ctx.shadowOffsetY = 34;
  rrect(ctx, s.x - BZ, s.y - BZ, s.w + 2 * BZ, s.h + 2 * BZ, 78); ctx.fillStyle = C.bezel; ctx.fill();
  ctx.restore();
  ctx.save();
  rrect(ctx, s.x, s.y, s.w, s.h, 62); ctx.clip();
  ctx.fillStyle = '#cfdcec'; ctx.fillRect(s.x, s.y, s.w, s.h);
  paint(s);
  ctx.restore();
  rrect(ctx, PX + dx - 62, s.y + 14, 124, 34, 17); ctx.fillStyle = C.bezel; ctx.fill();   // camera island
}
const shot = (ctx, img, s, dx = 0) => { if (img) ctx.drawImage(img, s.x + dx, s.y, s.w, s.h); };

// ---------------------------------------------------------------- frame pickers (pure functions of u)
const pad = (n) => String(n).padStart(4, '0');
const odd = (a, b, f) => clamp(a + 2 * Math.round((f - a) / 2), a, b);
// opening: recording frames 13..291 (60 fps) mapped onto beats 1..5 (x1.43): seal ~v2, flap ~v3, card ~v4-5
const fOpen = (u) => odd(13, 291, 13 + ((u - 1) / 4) * 278);
// home: real speed (30 fps) from beat 5; editor: real speed from beat 10
const fHome = (u) => odd(1, 73, 1 + (TS(u) - TS(5)) * 45);   // x1.5: names, countdown and YANIT are in by beat 7
const fEdit = (u) => odd(7, 57, 7 + Math.max(0, TS(u) - TS(10)) * 30);

const images = { hook: 'assets/seq/acilis/0001.jpg', logo: 'assets/logo/logo_img.svg',
  p1: 'assets/s/sayfalar/t4.5.jpg', p2: 'assets/s/sayfalar/t8.0.jpg', p3: 'assets/s/sayfalar/t15.5.jpg' };
// ~200 sequence frames: loaded in init() a few at a time with retries (decoding them all at once fails)
const SEQ = {};
for (let i = 13; i <= 291; i += 2) SEQ['o' + i] = `assets/s/acilis/${pad(i)}.jpg`;
for (let i = 1; i <= 73; i += 2) SEQ['h' + i] = `assets/s/anasayfa/${pad(i)}.jpg`;
for (let i = 7; i <= 57; i += 2) SEQ['e' + i] = `assets/s/duzenle/${pad(i)}.jpg`;
async function loadSeq(IMG) {
  const todo = Object.entries(SEQ);
  const worker = async () => {
    while (todo.length) {
      const [k, src] = todo.shift();
      for (let a = 0; a < 5 && !IMG[k]; a++) {
        const im = new Image(); im.src = src;
        try { await im.decode(); IMG[k] = im; } catch { await new Promise((r) => setTimeout(r, 50 * (a + 1))); }
      }
      if (!IMG[k]) console.error(`image "${k}" failed to load: ${src}`);
    }
  };
  await Promise.all(Array.from({ length: 4 }, worker));
}

// ---------------------------------------------------------------- headline: words rise out of a line mask
const TOP = 206, MAXW = 880;
const sizeCache = new Map();
function blockSize(ctx, lines, max) {
  const k = lines.join('|') + max;
  if (!sizeCache.has(k)) sizeCache.set(k, Math.min(...lines.map((l) => fitSize(ctx, l, 800, DISPLAY, MAXW, max, -0.03))));
  return sizeCache.get(k);
}
// spec: { lines: [[word, uIn], ...][], out, max, color, top, under }
function headline(ctx, u, spec) {
  const lines = spec.lines.map((l) => l.map((w) => w[0]).join(' '));
  const size = blockSize(ctx, lines, spec.max || 128);
  const f = font(size, 800, DISPLAY), lh = size * 1.04, tr = -0.03 * size;
  const top = spec.top ?? TOP;
  const sp = layout(ctx, ' ', f, tr).width;
  spec.lines.forEach((words, li) => {
    const base = top + size * 0.82 + li * lh;
    ctx.save(); ctx.beginPath(); ctx.rect(0, base - size * 1.02, W, size * 1.32); ctx.clip();
    let x = 72;
    words.forEach(([w, u0], wi) => {
      const L = layout(ctx, w, f, tr);
      const k = springU(u, u0, SPRING.snappy);
      const d = li * 0.05 + wi * 0.03;
      const ex = spec.out != null ? E.inCubic(prog(u, spec.out - 0.34 + d, spec.out + d)) : 0;
      if (k > 0 && ex < 1) {
        const y = base + (1 - k) * size * 1.15 - ex * size * 1.3;
        text(ctx, w, x, y, f, spec.color || C.plum, 'left', tr);
        if (spec.under === w) {   // gold underline drawn after the word lands
          const p = E.outCubic(prog(u, u0 + 0.15, u0 + 0.7));
          ctx.fillStyle = C.gold; ctx.fillRect(x, y + size * 0.16, L.width * p, Math.max(6, size * 0.075));
        }
      }
      x += L.width + sp;
    });
    ctx.restore();
  });
}

// gold tap ring where the recording's real tap happened
function tap(ctx, u, u0, x, y) {
  const p = prog(u, u0 - 0.12, u0 + 0.75);
  if (p <= 0 || p >= 1) return;
  const a = 1 - E.inQuad(p);
  ctx.save();
  ctx.globalAlpha = a; ctx.strokeStyle = C.gold; ctx.lineWidth = 7;
  ctx.beginPath(); ctx.arc(x, y, 26 + 80 * E.outCubic(p), 0, M.TAU); ctx.stroke();
  ctx.globalAlpha = a * 0.55; ctx.fillStyle = C.gold;
  ctx.beginPath(); ctx.arc(x, y, 30 * (1 - 0.6 * p), 0, M.TAU); ctx.fill();
  ctx.restore();
}

// ---------------------------------------------------------------- shots
// the first word is already rising on frame 0 (t = 0 is beat -0.746)
const S1 = { lines: [[['Gerçek', -0.86], ['bir', -0.66]], [['davetiye', -0.42], ['gibi', -0.2]], [['açılır.', 3]]], out: 5, under: 'açılır.' };
const S3 = { lines: [[['Hikâyeniz,', 5.05]], [['ayrıntılar', 5.3]], [['ve', 5.55], ['RSVP', 5.7]]], out: 8 };
const S4 = { lines: [[['Misafirlerinizin', 8.0]], [['gerçekten', 8.2]], [['kullanacağı', 8.4]], [['dört', 8.6], ['sayfa', 8.75]]], out: 10, max: 96, top: 184 };
const S5 = { lines: [[['Telefonunuzdan', 10.05]], [['düzenleyin', 10.3]]], out: 11.75 };

// Opening + home + pages + editor share one phone; the camera moves around it.
function scenePhone(ctx, u, I) {
  fill(ctx, C.ivory);
  const sealX = PX, sealY = PY + BZ + 0.60 * SH;
  const pillX = PX - SW / 2 + 0.875 * SW, pillY = PY + BZ + 0.036 * SH;
  // camera: hook starts close on the seal (log zoom out), editor pushes toward "Yayınla"
  let z = 2.0 ** (1 - E.outCubic(prog(u, -0.746, 0.95))), cx = sealX, cy = sealY;
  if (u > 10.4) { z = 1.22 ** E.inOutCubic(prog(u, 10.5, 11.5)); cx = pillX; cy = pillY; }
  const breathe = u > 1 && u < 5 ? 1.06 ** E.inOutSine(prog(u, 1, 5)) : u >= 5 && u < 8 ? 1.06 ** (1 - E.outCubic(prog(u, 5, 6))) : 1;
  ctx.save();
  M.zoomAbout(ctx, breathe, PX, PY);   // breathe pivots on the phone's top edge: it grows downward, never into the type
  M.zoomAbout(ctx, z, cx, cy);
  // shot 4 -> 5 whip: phones 880 px apart pan left together, both on screen mid-move
  const wp = E.inOutCubic(prog(u, 9.7, 10.06));
  const tilt = u >= 5 && u < 8 ? 0.05 * (1 - springU(u, 5, SPRING.gentle)) : 0;
  if (u < 10.06) {
    ctx.save();
    if (tilt) { ctx.translate(PX, PY + 600); ctx.rotate(tilt); ctx.translate(-PX, -(PY + 600)); }
    phone(ctx, -880 * wp, (s) => paintA(ctx, u, I, s));
    ctx.restore();
  }
  if (wp > 0) phone(ctx, 880 * (1 - wp), (s) => shot(ctx, I['e' + fEdit(u)], s));
  if (u < 2) tap(ctx, u, CUT.tap, sealX, sealY);
  tap(ctx, u, 11.4, pillX, pillY);
  ctx.restore();
}

// the content of phone A: hook still, opening, home, then the pages pushed in on the waltz's quarter notes
function paintA(ctx, u, I, s) {
  if (u < CUT.tap) return shot(ctx, I.hook, s);
  if (u < CUT.home) return shot(ctx, I['o' + fOpen(u)], s);
  if (u < CUT.pages) return shot(ctx, I['h' + fHome(u)], s);
  const pages = [I['h' + fHome(8)], I.p1, I.p2, I.p3], starts = [-1, CUT.pages, 8.667, 9.333];
  let n = 0; for (let i = 1; i < 4; i++) if (u >= starts[i]) n = i;
  const p = E.outCubic(prog(u, starts[n], starts[n] + 0.22));
  shot(ctx, pages[n - 1], s, -s.w * 0.35 * p);
  ctx.save(); ctx.shadowColor = 'rgba(0,0,0,0.18)'; ctx.shadowBlur = 30;
  shot(ctx, pages[n], s, s.w * (1 - p));
  ctx.restore();
}

// "Yayınla" (the editor's real plum button) grows into the whole frame
function pillGrow(ctx, u) {
  const p = E.inOutCubic(prog(u, 11.5, 12));
  if (p <= 0) return;
  // the button's rect in the recording (x .775-.975, y .010-.063 of the screen), seen through the camera push
  const s = scr(0), z = 1.22, cx = s.x + 0.875 * SW, cy = s.y + 0.036 * SH;
  const tx = (x) => cx + (x - cx) * z, ty = (y) => cy + (y - cy) * z;
  const x0 = tx(s.x + 0.775 * SW), y0 = ty(s.y + 0.0099 * SH), x1 = tx(s.x + 0.975 * SW), y1 = ty(s.y + 0.0627 * SH);
  const x = lerp(x0, -10, p), y = lerp(y0, -10, p), w = lerp(x1 - x0, W + 20, p), h = lerp(y1 - y0, H + 20, p);
  rrect(ctx, x, y, w, h, lerp((y1 - y0) / 2, 0, p)); ctx.fillStyle = C.plum; ctx.fill();
}

// end: plum card with the CTA, then the ivory signature (the site's own wordmark) as the last hold
const S6 = { lines: [[['Kendi', 11.9]], [['isimlerinizle', 12.1]], [['deneyin', 12.35]]], out: 13.6, color: C.ivory, max: 150, top: 640 };
function sceneEnd(ctx, u, I) {
  fill(ctx, C.plum);
  headline(ctx, u, S6);
  const wp = E.inOutCubic(prog(u, 13.5, 13.92));       // ivory rises from the bottom, both on screen
  if (wp <= 0) return;
  ctx.fillStyle = C.ivory; ctx.fillRect(0, H * (1 - wp), W, H * wp + 2);
  const lw = 780, lh = lw * 225 / 1308, lx = (W - lw) / 2, ly = 830;
  const k = springU(u, 13.82, SPRING.gentle);
  if (k > 0 && I.logo) {
    ctx.save(); ctx.beginPath(); ctx.rect(0, ly - 30, W, lh + 60); ctx.clip();
    ctx.drawImage(I.logo, lx, ly + (1 - k) * (lh + 40), lw, lh);
    ctx.restore();
  }
  const kp = springU(u, 14.2, SPRING.snappy);
  if (kp > 0) {
    ctx.save(); ctx.beginPath(); ctx.rect(0, ly + lh + 30, W, 90); ctx.clip();
    text(ctx, 'bkestudio.com/tr', W / 2, ly + lh + 98 + (1 - kp) * 70, font(46, 500, UI), C.plum, 'center', 1);
    ctx.restore();
  }
}

M.film({
  fonts: [font(100, 800, DISPLAY), font(46, 500, UI)],
  images,
  hits: HITS,
  samples: 12,
  async init(ctx, IMG) {   // load the latin-ext halves too (ğ ş İ): the harness only samples ASCII
    await loadSeq(IMG);
    await Promise.all([document.fonts.load(font(100, 800, DISPLAY), 'ğşİĞŞıçöüâ'), document.fonts.load(font(46, 500, UI), 'ğşİĞŞıçöüâ')]);
  },
  draw(ctx, u, t, I) {
    if (u < 12) {
      scenePhone(ctx, u, I);
      if (u < 5) headline(ctx, u, S1);
      else if (u < 8) headline(ctx, u, S3);
      else if (u < 10) headline(ctx, u, S4);
      else headline(ctx, u, S5);
      pillGrow(ctx, u);
    } else sceneEnd(ctx, u, I);
  },
});
