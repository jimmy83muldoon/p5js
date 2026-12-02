/*
  Gloria — matchbook studies
  ---------------------------------------------------------------
  Renders five matchbook cover concepts for Gloria (Williamsburg, Brooklyn)
  as print-ready flat strips (with bleed) plus closed / open mockups.

  Keys:  1–5 choose a concept · 0 overview · S save board PNG
         P save print strip PNG (600 dpi, with 1/8" bleed)

  All geometry is in inches. Dimensions follow a standard US 20-strike
  book (≈1.5" × 1.75" closed) but are approximate — always drop the art
  onto your printer's own dieline before ordering.
*/

// ---------------------------------------------------------------- copy
// Edit these before printing; confirm details with the restaurant.
const CONFIG = {
  name: 'Gloria',
  street: '544 Union Ave',
  streetLong: '544 Union Avenue',
  hood: 'Williamsburg',
  borough: 'Brooklyn',
  city: 'Brooklyn, N.Y.',
  tagline: 'All day',
};

// --------------------------------------------------------------- geometry
const W = 1.5;          // cover width
const FLAP = 0.375;     // tuck flap (folds up over the front, holds staple)
const PANEL = 1.75;     // front & back panel height
const SPINE = 0.1875;   // top fold
const BLEED = 0.125;
const H = FLAP + PANEL + SPINE + PANEL; // 4.0625" flat strip
const DPI = 600;

// Flat strip, outside face up, top → bottom of the image.
// The back is printed upside-down relative to the front (it is folded over
// the spine). The flap folds twice, so it reads upright like the front.
const FACES = {
  flap:  { y: 0,                     h: FLAP,  rot: false },
  back:  { y: FLAP,                  h: PANEL, rot: true  },
  spine: { y: FLAP + PANEL,          h: SPINE, rot: false },
  front: { y: FLAP + PANEL + SPINE,  h: PANEL, rot: false },
};
// On the back panel (in its upright coordinates) the striker sits at the bottom.
const STRIKER = { y: PANEL - 0.30, h: 0.22 };
// Bottom of the front panel is hidden behind the flap when closed.
const FRONT_SAFE = PANEL - FLAP - 0.04;

// ---------------------------------------------------------------- helpers
function rng(seed) { // mulberry32
  return function () {
    seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Draw `fn(g, w, h)` in a face's own upright coordinates.
function face(g, name, fn) {
  const f = FACES[name];
  g.push();
  g.translate(0, f.y);
  if (f.rot) { g.translate(W, f.h); g.rotate(Math.PI); }
  fn(g, W, f.h);
  g.pop();
}

// Text with manual tracking (em fraction). align: LEFT | CENTER | RIGHT
function tracked(g, str, x, y, track, align = 'center') {
  const sz = g.textSize();
  const chars = [...str];
  const widths = chars.map(c => g.textWidth(c));
  const total = widths.reduce((a, b) => a + b, 0) + track * sz * (chars.length - 1);
  let cx = align === 'center' ? x - total / 2 : align === 'right' ? x - total : x;
  // Draw glyphs at a large size under an inverse scale: Chrome drops single
  // punctuation glyphs at sub-pixel font sizes.
  const k = sz < 4 ? 100 : 1;
  g.push(); g.textAlign(g.LEFT, g.BASELINE); g.scale(1 / k); g.textSize(sz * k);
  chars.forEach((c, i) => { g.text(c, cx * k, y * k); cx += widths[i] + track * sz; });
  g.pop(); g.textSize(sz);
  return total;
}

function speckle(g, seed, n, cols, rMin, rMax, x0 = -BLEED, y0 = -BLEED, w = W + 2 * BLEED, h = H + 2 * BLEED) {
  const r = rng(seed);
  g.push(); g.noStroke();
  for (let i = 0; i < n; i++) {
    const c = cols[Math.floor(r() * cols.length)];
    g.fill(c);
    const x = x0 + r() * w, y = y0 + r() * h, s = rMin + r() * (rMax - rMin);
    if (r() < 0.3) { g.push(); g.translate(x, y); g.rotate(r() * Math.PI); g.rect(0, 0, s * 4, s * 0.6); g.pop(); }
    else g.circle(x, y, s);
  }
  g.pop();
}

function fillAll(g, c) { g.push(); g.noStroke(); g.fill(c); g.rect(-BLEED, -BLEED, W + 2 * BLEED, H + 2 * BLEED); g.pop(); }
function band(g, name, c) { const f = FACES[name]; g.push(); g.noStroke(); g.fill(c); g.rect(-BLEED, f.y, W + 2 * BLEED, f.h); g.pop(); }

// ---------------------------------------------------------------- concepts
const CONCEPTS = [
  {
    key: 'booth',
    title: 'Corner Booth',
    blurb: 'Old-Brooklyn supper-club matchbook: cream board, oxblood script, double rule. It looks like it has been on the bar since 1958.',
    paper: '#F1E6D2', ink: '#6E1A1A', accent: '#B08A4A', heads: '#8E1F1A', inside: '#F4EEE3',
    insideMsg: ['Thank you', 'for coming in.'], insideFont: ['Playfair Display', 'italic'],
    fonts: 'Pinyon Script · Playfair Display', print: '2 spot colors (oxblood, metallic gold) on cream',
    draw(g) {
      const { paper, ink, accent } = this;
      fillAll(g, paper);
      speckle(g, 11, 260, ['#d8c9ae88', '#ffffff66'], 0.004, 0.012);
      band(g, 'spine', ink);
      band(g, 'flap', ink);

      face(g, 'front', (g, w) => {
        const top = 0.09, bot = FRONT_SAFE;
        g.noFill(); g.stroke(ink); g.strokeWeight(0.014); g.rect(0.09, top, w - 0.18, bot - top);
        g.strokeWeight(0.005); g.rect(0.125, top + 0.035, w - 0.25, bot - top - 0.07);
        g.noStroke(); g.fill(accent);
        star(g, w / 2, top + 0.18, 0.035, 0.014);
        g.fill(ink); g.textFont('Pinyon Script'); g.textAlign(g.CENTER, g.BASELINE); g.textSize(0.52);
        g.text(CONFIG.name, w / 2 + 0.02, 0.86);
        g.textFont('Playfair Display'); g.textStyle(g.BOLD); g.textSize(0.068);
        tracked(g, CONFIG.city.toUpperCase(), w / 2, 1.06, 0.28);
        g.stroke(accent); g.strokeWeight(0.006); g.line(w / 2 - 0.18, 1.13, w / 2 + 0.18, 1.13);
        g.textStyle(g.NORMAL);
      });

      face(g, 'spine', (g, w, h) => {
        g.fill(paper); g.noStroke(); g.textFont('Playfair Display'); g.textStyle(g.BOLD); g.textSize(0.075);
        tracked(g, `${CONFIG.name.toUpperCase()}  ·  ${CONFIG.street.toUpperCase()}`, w / 2, h / 2 + 0.026, 0.2);
        g.textStyle(g.NORMAL);
      });

      face(g, 'back', (g, w) => {
        g.noStroke(); g.fill(ink); g.textAlign(g.CENTER, g.BASELINE);
        g.textFont('Playfair Display'); g.textStyle(g.ITALIC); g.textSize(0.16);
        g.text(CONFIG.name, w / 2, 0.40);
        g.textStyle(g.NORMAL);
        g.stroke(accent); g.strokeWeight(0.006); g.line(w / 2 - 0.25, 0.49, w / 2 + 0.25, 0.49); g.noStroke();
        g.textSize(0.085); g.text(CONFIG.streetLong, w / 2, 0.66);
        g.text(`${CONFIG.hood}, ${CONFIG.borough}`, w / 2, 0.79);
        g.textStyle(g.BOLD); g.textSize(0.062); tracked(g, CONFIG.tagline.toUpperCase() + ' · EVERY DAY', w / 2, 1.0, 0.3);
        g.textStyle(g.NORMAL);
        g.fill(accent); star(g, w / 2, 1.17, 0.028, 0.011);
      });

      face(g, 'flap', (g, w, h) => {
        g.fill(paper); g.noStroke(); g.textFont('Playfair Display'); g.textStyle(g.BOLD); g.textSize(0.05);
        tracked(g, 'CLOSE COVER BEFORE STRIKING', w / 2, h * 0.40, 0.22);
        g.textStyle(g.NORMAL);
      });
    },
  },

  {
    key: 'firstlight',
    title: 'First Light',
    blurb: 'Quiet and modernist. Speckled kraft board, one fine black line drawing of the sun on the water, and a small lowercase wordmark. Nods to the all-day, early-morning hours.',
    paper: '#BC9168', ink: '#16130F', accent: '#16130F', heads: '#16130F', inside: '#C59C74',
    insideMsg: ['first light', 'to last call.'], insideFont: ['Space Grotesk', 'normal'],
    fonts: 'Space Grotesk', print: '1 color (black) on recycled kraft',
    draw(g) {
      const { paper, ink } = this;
      fillAll(g, paper);
      speckle(g, 22, 1600, ['#5b3d2266', '#3a281833', '#e6c9a455', '#2a1d1299'], 0.004, 0.016);

      face(g, 'front', (g, w) => {
        const cx = w / 2, hy = 0.70;
        g.noFill(); g.stroke(ink); g.strokeWeight(0.011); g.strokeCap(g.SQUARE);
        g.arc(cx, hy, 0.62, 0.62, Math.PI, Math.PI * 2);
        const lines = [[0.52, 0.06], [0.40, 0.12], [0.28, 0.18], [0.16, 0.24], [0.06, 0.30]];
        g.line(0.16, hy, w - 0.16, hy);
        lines.forEach(([half, dy]) => g.line(cx - half, hy + dy, cx + half, hy + dy));
        g.noStroke(); g.fill(ink); g.textFont('Space Grotesk'); g.textStyle(g.BOLD);
        g.textSize(0.15); g.textAlign(g.LEFT, g.BASELINE); g.text(CONFIG.name.toLowerCase(), 0.16, FRONT_SAFE - 0.09);
        g.textStyle(g.NORMAL); g.textSize(0.052); g.textAlign(g.RIGHT, g.BASELINE);
        g.text(CONFIG.borough.toLowerCase(), w - 0.16, FRONT_SAFE - 0.09);
      });

      face(g, 'spine', (g, w, h) => {
        g.noStroke(); g.fill(ink); g.textFont('Space Grotesk'); g.textSize(0.07); g.textAlign(g.CENTER, g.CENTER);
        g.text(CONFIG.name.toLowerCase(), w / 2, h / 2 - 0.008);
      });

      face(g, 'back', (g, w) => {
        g.noStroke(); g.fill(ink); g.textFont('Space Grotesk'); g.textAlign(g.LEFT, g.BASELINE);
        g.textSize(0.072); const lh = 0.098; let y = 0.32;
        [CONFIG.name.toLowerCase(), CONFIG.street.toLowerCase(), CONFIG.hood.toLowerCase(), CONFIG.borough.toLowerCase() + ', ny']
          .forEach((t, i) => { g.textStyle(i === 0 ? g.BOLD : g.NORMAL); g.text(t, 0.16, y); y += lh; });
        g.textStyle(g.NORMAL);
        g.noFill(); g.stroke(ink); g.strokeWeight(0.009);
        g.arc(w - 0.30, 1.12, 0.2, 0.2, Math.PI, Math.PI * 2); g.line(w - 0.44, 1.12, w - 0.16, 1.12);
        g.noStroke(); g.fill(ink); g.textSize(0.052); g.text(CONFIG.tagline.toLowerCase(), 0.16, 1.135);
      });

      face(g, 'flap', (g, w, h) => {
        g.stroke(ink); g.strokeWeight(0.009); g.line(0.16, h * 0.5, w - 0.16, h * 0.5);
      });
    },
  },

  {
    key: 'lastcall',
    title: 'Last Call',
    blurb: 'For late-night Williamsburg: midnight-navy board with a fluorescent-pink script, like the neon in the window. Collectors keep the neon books.',
    paper: '#14152A', ink: '#FF3E8E', accent: '#FFD447', heads: '#FF3E8E', inside: '#E9E6EF',
    insideMsg: ['stay for', 'one more.'], insideFont: ['Yellowtail', 'normal'],
    fonts: 'Yellowtail · DM Mono', print: 'Fluorescent pink + yellow spot inks on navy (glow is a screen preview only)',
    draw(g) {
      const { paper, ink, accent } = this;
      fillAll(g, paper);
      speckle(g, 33, 300, ['#ffffff10', '#00000030'], 0.004, 0.012);
      band(g, 'spine', ink);

      face(g, 'front', (g, w) => {
        g.push();
        g.drawingContext.shadowColor = ink; g.drawingContext.shadowBlur = 0.05 * DPI;
        g.noStroke(); g.fill(ink); g.textFont('Yellowtail'); g.textAlign(g.CENTER, g.BASELINE); g.textSize(0.5);
        g.text(CONFIG.name, w / 2 - 0.02, 0.86);
        g.noFill(); g.stroke(ink); g.strokeWeight(0.018); g.strokeCap(g.ROUND);
        g.bezier(0.30, 0.97, 0.6, 0.90, 0.95, 0.99, 1.22, 0.92);
        g.pop();
        g.noStroke(); g.fill(accent);
        moon(g, w / 2, 0.29, 0.12, paper);
        star(g, w / 2 - 0.22, 0.25, 0.022, 0.009); star(g, w / 2 + 0.24, 0.33, 0.018, 0.007);
        g.textFont('DM Mono'); g.textSize(0.058);
        tracked(g, 'OPEN LATE · ' + CONFIG.borough.toUpperCase(), w / 2, 1.17, 0.18);
      });

      face(g, 'spine', (g, w, h) => {
        g.noStroke(); g.fill(paper); g.textFont('DM Mono'); g.textStyle(g.BOLD); g.textSize(0.068);
        tracked(g, CONFIG.name.toUpperCase() + ' · OPEN LATE', w / 2, h / 2 + 0.023, 0.2);
        g.textStyle(g.NORMAL);
      });

      face(g, 'back', (g, w) => {
        g.push();
        g.drawingContext.shadowColor = ink; g.drawingContext.shadowBlur = 0.03 * DPI;
        g.noFill(); g.stroke(ink); g.strokeWeight(0.014); g.rect(0.16, 0.16, w - 0.32, 1.02, 0.18);
        g.pop();
        g.noStroke(); g.fill(ink); g.textAlign(g.CENTER, g.BASELINE);
        g.textFont('Yellowtail'); g.textSize(0.2); g.text(CONFIG.name, w / 2, 0.50);
        g.textFont('DM Mono'); g.textSize(0.068);
        tracked(g, CONFIG.street.toUpperCase(), w / 2, 0.75, 0.12);
        tracked(g, CONFIG.hood.toUpperCase() + ', BK', w / 2, 0.88, 0.12);
        g.fill(accent); tracked(g, '★ ★ ★', w / 2, 1.06, 0.2);
      });

      face(g, 'flap', (g, w, h) => {
        g.noStroke(); g.fill(ink); g.textFont('DM Mono'); g.textSize(0.048);
        tracked(g, 'CLOSE COVER BEFORE STRIKING', w / 2, h * 0.40, 0.12);
      });
    },
  },

  {
    key: 'wrap',
    title: 'Wraparound',
    blurb: 'One giant word wrapped around the whole cover. Each face shows only a cropped piece; the whole word appears when the book is opened flat. Bold enough to read from across the bar.',
    paper: '#F6D57A', ink: '#E0412B', accent: '#1E1B18', heads: '#E0412B', inside: '#F8EFD9',
    insideMsg: ['G·L·O·R·I·A'], insideFont: ['Anton', 'normal'],
    fonts: 'Anton · DM Mono', print: '2 colors (tomato, black) on butter yellow',
    draw(g) {
      const { paper, ink, accent } = this;
      fillAll(g, paper);
      // giant word along the strip, reading bottom → top (front first)
      g.push();
      g.translate(W / 2, H / 2); g.rotate(-Math.PI / 2);
      g.noStroke(); g.fill(ink); g.textFont('Anton'); g.textAlign(g.CENTER, g.CENTER);
      // length fits the strip; cross-strip squash so caps nearly fill the width
      const word = CONFIG.name.toUpperCase();
      const target = H - 0.1;
      g.textSize(1); const sz = target / g.textWidth(word);
      const cap = sz * 0.74, k = (W * 0.9) / cap;
      g.scale(1, k); g.textSize(sz); g.textAlign(g.CENTER, g.BASELINE); g.text(word, 0, cap / 2);
      g.pop();

      face(g, 'front', (g, w) => {
        g.noStroke(); g.fill(accent); g.textFont('DM Mono'); g.textSize(0.056);
        g.textAlign(g.LEFT, g.BASELINE); g.text('NO. 544', 0.1, 0.16);
        g.textAlign(g.RIGHT, g.BASELINE); g.text('BKLYN', w - 0.1, 0.16);
      });

      face(g, 'spine', (g, w, h) => {
        g.noStroke(); g.fill(accent); g.rect(-BLEED, 0, w + 2 * BLEED, h);
        g.fill(paper); g.textFont('DM Mono'); g.textStyle(g.BOLD); g.textSize(0.066);
        tracked(g, `${CONFIG.street.toUpperCase()} · ${CONFIG.hood.toUpperCase()}`, w / 2, h / 2 + 0.023, 0.1);
        g.textStyle(g.NORMAL);
      });

      face(g, 'back', (g, w) => {
        g.noStroke(); g.fill(paper); g.rect(0.12, 0.12, 0.86, 0.36);
        g.fill(accent); g.textFont('DM Mono'); g.textSize(0.052); g.textAlign(g.LEFT, g.BASELINE);
        g.text(CONFIG.streetLong.toUpperCase(), 0.16, 0.24);
        g.text(CONFIG.hood.toUpperCase(), 0.16, 0.32);
        g.text(CONFIG.borough.toUpperCase() + ' NY', 0.16, 0.40);
      });

      face(g, 'flap', (g, w, h) => {
        g.noStroke(); g.fill(accent); g.rect(-BLEED, 0, w + 2 * BLEED, h);
        g.fill(paper); g.textFont('DM Mono'); g.textSize(0.05);
        tracked(g, 'CLOSE COVER BEFORE STRIKING', w / 2, h * 0.40, 0.1);
      });
    },
  },

  {
    key: 'tile',
    title: 'Union Tile',
    blurb: 'Sun-bleached all-day cafe: eucalyptus green and chalk checks, an arched-window badge, and a terracotta spine. Bright and warm, with an Australian touch.',
    paper: '#2F5B4B', ink: '#EFE7D6', accent: '#C9694A', heads: '#C9694A', inside: '#F2ECDF',
    insideMsg: ['Cheers.'], insideFont: ['Fraunces', 'italic'],
    fonts: 'Fraunces · Space Grotesk', print: '3 colors (green, chalk, terracotta)',
    draw(g) {
      const { paper, ink, accent } = this;
      fillAll(g, paper);

      face(g, 'front', (g, w) => {
        // arched window badge
        const aw = 0.98, ax = (w - aw) / 2, top = 0.14, bot = FRONT_SAFE - 0.08;
        g.noStroke(); g.fill(ink);
        g.rect(ax, top + aw / 2, aw, bot - top - aw / 2); g.arc(w / 2, top + aw / 2, aw, aw, Math.PI, 2 * Math.PI);
        g.noFill(); g.stroke(paper); g.strokeWeight(0.008);
        const ins = 0.045, iw = aw - ins * 2;
        g.beginShape();
        g.vertex(ax + ins, bot - ins); g.vertex(ax + ins, top + aw / 2);
        for (let a = Math.PI; a <= 2 * Math.PI + 1e-6; a += Math.PI / 40) g.vertex(w / 2 + Math.cos(a) * iw / 2, top + aw / 2 + Math.sin(a) * iw / 2);
        g.vertex(ax + aw - ins, bot - ins); g.endShape(g.CLOSE);
        g.noStroke(); g.fill(accent); g.circle(w / 2, top + 0.24, 0.12);
        g.fill(paper); g.textFont('Fraunces'); g.textStyle(g.ITALIC); g.textAlign(g.CENTER, g.BASELINE); g.textSize(0.3);
        g.text(CONFIG.name, w / 2, 0.80);
        g.textStyle(g.NORMAL); g.textFont('Space Grotesk'); g.textStyle(g.BOLD); g.textSize(0.05);
        tracked(g, CONFIG.tagline.toUpperCase() + ' · ' + CONFIG.hood.toUpperCase(), w / 2, 1.02, 0.18);
        g.textStyle(g.NORMAL);
      });

      face(g, 'spine', (g, w, h) => {
        g.noStroke(); g.fill(accent); g.rect(-BLEED, 0, w + 2 * BLEED, h);
        g.fill(ink); g.textFont('Space Grotesk'); g.textStyle(g.BOLD); g.textSize(0.066);
        tracked(g, CONFIG.name.toUpperCase() + ' · ALL DAY', w / 2, h / 2 + 0.023, 0.22);
        g.textStyle(g.NORMAL);
      });

      face(g, 'back', (g, w) => {
        const s = 0.1875;
        g.noStroke(); g.fill(ink);
        for (let r = -1; r * s < PANEL + s; r++) for (let c = -1; c * s < w + s; c++) if ((r + c) % 2 === 0) g.rect(c * s, r * s, s, s);
        g.fill(ink); g.stroke(paper); g.strokeWeight(0.01); g.rect(0.22, 0.30, w - 0.44, 0.78, 0.04);
        g.noStroke(); g.fill(paper); g.textAlign(g.CENTER, g.BASELINE);
        g.textFont('Fraunces'); g.textStyle(g.ITALIC); g.textSize(0.15); g.text(CONFIG.name, w / 2, 0.53);
        g.textStyle(g.NORMAL); g.textFont('Space Grotesk'); g.textSize(0.06);
        g.text(CONFIG.street, w / 2, 0.71); g.text(`${CONFIG.hood}, BK`, w / 2, 0.81);
        g.fill(accent); g.circle(w / 2, 0.95, 0.05);
      });

      face(g, 'flap', (g, w, h) => {
        g.noStroke(); g.fill(ink); g.rect(-BLEED, 0, w + 2 * BLEED, h);
        g.fill(paper); g.textFont('Space Grotesk'); g.textStyle(g.BOLD); g.textSize(0.048);
        tracked(g, 'CLOSE COVER BEFORE STRIKING', w / 2, h * 0.40, 0.18);
        g.textStyle(g.NORMAL);
      });
    },
  },
];

function star(g, x, y, ro, ri) {
  g.beginShape();
  for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? ri : ro; g.vertex(x + Math.cos(a) * r, y + Math.sin(a) * r); }
  g.endShape(g.CLOSE);
}
function moon(g, x, y, d, bg) {
  g.circle(x, y, d); g.push(); g.fill(bg); g.circle(x + d * 0.28, y - d * 0.12, d * 0.86); g.pop();
}

// Common print furniture: striker strip on the back.
function drawStriker(g) {
  face(g, 'back', (g, w) => {
    g.noStroke(); g.fill('#3b3530'); g.rect(0.1, STRIKER.y, w - 0.2, STRIKER.h, 0.015);
    speckle(g, 7, 900, ['#6a625a', '#1e1a17', '#8a8178'], 0.004, 0.01, 0.1, STRIKER.y, w - 0.2, STRIKER.h);
  });
}

// ---------------------------------------------------------------- build
let strips = [];   // p5.Graphics at DPI, flat strip incl. bleed
let closedFront = [], closedBack = [];
let current = 1;   // 0 = overview
let grain;

function buildStrip(concept) {
  const g = createGraphics(Math.round((W + 2 * BLEED) * DPI), Math.round((H + 2 * BLEED) * DPI));
  g.pixelDensity(1);
  g.push(); g.scale(DPI); g.translate(BLEED, BLEED);
  concept.draw(g);
  drawStriker(g);
  g.pop();
  return g;
}

const px = v => Math.round(v * DPI);
function region(strip, name) {
  const f = FACES[name];
  return strip.get(px(BLEED), px(BLEED + f.y), px(W), px(f.h));
}

function buildClosed(strip) {
  const fr = region(strip, 'front'), fl = region(strip, 'flap'), bk = region(strip, 'back');
  const front = createGraphics(px(W), px(PANEL)); front.pixelDensity(1);
  front.image(fr, 0, 0);
  // flap overlaps the bottom of the front
  front.push(); front.drawingContext.shadowColor = 'rgba(0,0,0,0.35)'; front.drawingContext.shadowBlur = 18; front.drawingContext.shadowOffsetY = -4;
  front.image(fl, 0, px(PANEL - FLAP)); front.pop();
  staple(front, px(W / 2), px(PANEL - FLAP * 0.28));
  const back = createGraphics(px(W), px(PANEL)); back.pixelDensity(1);
  back.push(); back.translate(px(W), px(PANEL)); back.rotate(Math.PI); back.image(bk, 0, 0); back.pop();
  return { front, back };
}

function staple(g, x, y) {
  const w = px(0.42), h = px(0.045);
  g.push(); g.rectMode(g.CENTER); g.noStroke();
  g.fill(0, 60); g.rect(x + 2, y + 3, w, h, h / 2);
  g.fill('#b9bcc0'); g.rect(x, y, w, h, h / 2);
  g.fill(255, 140); g.rect(x, y - h * 0.18, w * 0.94, h * 0.25, h);
  g.pop();
}

function makeGrain() {
  const g = createGraphics(512, 512); g.pixelDensity(1); g.loadPixels();
  const r = rng(99);
  for (let i = 0; i < g.pixels.length; i += 4) { const v = 128 + (r() - 0.5) * 70; g.pixels[i] = g.pixels[i + 1] = g.pixels[i + 2] = v; g.pixels[i + 3] = 22; }
  g.updatePixels(); return g;
}

// ---------------------------------------------------------------- p5
const BOARD = { w: 1600, h: 1000 };
const FAMILIES = ['Anton', 'DM Mono', 'Fraunces', 'Pinyon Script', 'Playfair Display', 'Space Grotesk', 'Yellowtail'];

function setup() {
  const c = createCanvas(BOARD.w, BOARD.h);
  c.parent('stage');
  pixelDensity(2);
  noLoop();
  const loads = [];
  FAMILIES.forEach(f => ['400', '700', 'italic 400', 'italic 700'].forEach(s => loads.push(document.fonts.load(`${s} 40px "${f}"`))));
  Promise.all(loads).catch(() => {}).then(() => document.fonts.ready).then(() => {
    grain = makeGrain();
    strips = CONCEPTS.map(buildStrip);
    strips.forEach(s => { const c = buildClosed(s); closedFront.push(c.front); closedBack.push(c.back); });
    buildUI();
    const hash = parseInt(location.hash.slice(1), 10);
    if (!isNaN(hash) && hash >= 0 && hash <= CONCEPTS.length) current = hash;
    setCurrent(current);
    window.__ready = true;
  });
}

function buildUI() {
  const ui = document.getElementById('ui');
  const mk = (label, fn) => { const b = document.createElement('button'); b.textContent = label; b.onclick = fn; ui.appendChild(b); return b; };
  mk('Overview', () => setCurrent(0)).dataset.i = 0;
  CONCEPTS.forEach((c, i) => { mk(`${i + 1}. ${c.title}`, () => setCurrent(i + 1)).dataset.i = i + 1; });
  const sep = document.createElement('span'); sep.className = 'sep'; ui.appendChild(sep);
  mk('Save board PNG', () => saveCanvas(`gloria-${current ? CONCEPTS[current - 1].key : 'overview'}-board`, 'png'));
  mk('Save print strip (600 dpi)', savePrint);
  const hint = document.createElement('span'); hint.className = 'hint'; hint.textContent = 'keys 0–5 · S · P'; ui.appendChild(hint);
}

function setCurrent(i) {
  current = i;
  document.querySelectorAll('#ui button[data-i]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.i === i)));
  history.replaceState(null, '', '#' + i);
  redraw();
}

function savePrint() {
  const i = current ? current - 1 : 0;
  strips[i].save(`gloria-${CONCEPTS[i].key}-print-strip-600dpi.png`);
}

function keyPressed() {
  if (key >= '0' && key <= String(CONCEPTS.length)) setCurrent(+key);
  if (key === 's' || key === 'S') saveCanvas(`gloria-${current ? CONCEPTS[current - 1].key : 'overview'}-board`, 'png');
  if (key === 'p' || key === 'P') savePrint();
}

function draw() {
  if (!strips.length) { background('#E9E5DE'); return; }
  background('#E9E5DE');
  image(grain, 0, 0, width, height);
  if (current === 0) drawOverview(); else drawBoard(current - 1);
}

// --------------------------------------------------------------- mockups
function shadowed(fn, blur = 34, oy = 14, a = 0.28) {
  push();
  drawingContext.shadowColor = `rgba(40,30,20,${a})`; drawingContext.shadowBlur = blur; drawingContext.shadowOffsetY = oy;
  fn(); pop();
}

function mockClosed(img, x, y, s, angle = 0) {
  const w = W * s, h = PANEL * s;
  push(); translate(x + w / 2, y + h / 2); rotate(angle);
  shadowed(() => { noStroke(); fill(0); rect(-w / 2, -h / 2, w, h, 3); });
  drawingContext.save();
  drawingContext.beginPath(); drawingContext.roundRect(-w / 2, -h / 2, w, h, 3); drawingContext.clip();
  image(img, -w / 2, -h / 2, w, h);
  // light falloff + top fold highlight
  const grd = drawingContext.createLinearGradient(-w / 2, -h / 2, w / 2, h / 2);
  grd.addColorStop(0, 'rgba(255,255,255,0.10)'); grd.addColorStop(0.6, 'rgba(255,255,255,0)'); grd.addColorStop(1, 'rgba(0,0,0,0.10)');
  drawingContext.fillStyle = grd; drawingContext.fillRect(-w / 2, -h / 2, w, h);
  drawingContext.fillStyle = 'rgba(255,255,255,0.25)'; drawingContext.fillRect(-w / 2, -h / 2, w, 1.5);
  image(grain, -w / 2, -h / 2, w, h);
  drawingContext.restore();
  pop();
}

function mockOpen(ci, x, y, s) {
  const c = CONCEPTS[ci], strip = strips[ci];
  const w = W * s;
  const coverH = PANEL * s, spineH = SPINE * s, backH = PANEL * s;
  const total = coverH + spineH + backH;
  // silhouette shadow
  shadowed(() => { noStroke(); fill(0); rect(x, y, w, total, 3); });
  // inside of front cover (flipped up)
  noStroke(); fill(c.inside); rect(x, y, w, coverH + spineH + backH, 3);
  image(grain, x, y, w, total);
  // inside message
  fill(c.key === 'firstlight' ? c.ink : c.key === 'lastcall' ? '#14152A' : c.key === 'tile' ? c.paper : c.ink);
  textAlign(CENTER, CENTER); textFont(c.insideFont[0]); textStyle(c.insideFont[1] === 'italic' ? ITALIC : NORMAL);
  const msz = c.insideFont[0] === 'Yellowtail' ? 0.2 : c.insideFont[0] === 'Anton' ? 0.17 : 0.14;
  textSize(msz * s);
  const lines = c.insideMsg; const lh = msz * s * 1.15;
  lines.forEach((t, i) => text(t, x + w / 2, y + coverH * 0.5 + (i - (lines.length - 1) / 2) * lh));
  textStyle(NORMAL);
  // spine crease
  fill(0, 30); rect(x, y + coverH, w, spineH);
  fill(255, 40); rect(x, y + coverH, w, 1);
  // matches: 2 rows × 10
  const by = y + coverH + spineH;
  const pitch = (W - 0.12) / 10 * s, sw = pitch * 0.78, stickTop = by + 0.10 * s, stickBot = by + backH;
  drawRow(x + 0.06 * s, stickTop, stickBot, pitch, sw, c.heads, 0.82, s);
  drawRow(x + 0.06 * s, stickTop + 0.20 * s, stickBot, pitch, sw, c.heads, 1, s);
  // flap (outside face) over comb base + staple
  const fl = region(strip, 'flap');
  shadowed(() => image(fl, x, by + backH - FLAP * s, w, FLAP * s), 10, -3, 0.35);
  push(); translate(x + w / 2, by + backH - FLAP * s * 0.28); rectMode(CENTER); noStroke();
  fill('#b9bcc0'); rect(0, 0, 0.42 * s, 0.045 * s, 4); fill(255, 140); rect(0, -0.008 * s, 0.4 * s, 0.012 * s, 4); pop();
}

function drawRow(x0, top, bot, pitch, sw, head, shade, s) {
  for (let i = 0; i < 10; i++) {
    const x = x0 + i * pitch + (pitch - sw) / 2;
    noStroke();
    fill(232 * shade, 226 * shade, 214 * shade); rect(x, top + 0.06 * s, sw, bot - top - 0.06 * s);
    fill(0, 25); rect(x + sw - 1.5, top + 0.06 * s, 1.5, bot - top - 0.06 * s);
    const hc = color(head); hc.setRed(red(hc) * shade); hc.setGreen(green(hc) * shade); hc.setBlue(blue(hc) * shade);
    fill(hc); rect(x - sw * 0.06, top, sw * 1.12, 0.15 * s, sw * 0.5, sw * 0.5, sw * 0.2, sw * 0.2);
    fill(255, 70); ellipse(x + sw * 0.3, top + 0.04 * s, sw * 0.3, 0.035 * s);
  }
}

function drawStripDiagram(ci, x, y, s) {
  const strip = strips[ci];
  const sw = (W + 2 * BLEED) * s, sh = (H + 2 * BLEED) * s;
  shadowed(() => image(strip, x, y, sw, sh), 18, 6, 0.18);
  const tx = x + BLEED * s, ty = y + BLEED * s;
  // trim
  push(); noFill(); stroke(0, 160); strokeWeight(1);
  rect(tx, ty, W * s, H * s);
  // folds
  drawingContext.setLineDash([4, 4]); stroke(255, 255, 255, 220);
  [FACES.back.y, FACES.spine.y, FACES.front.y].forEach(fy => line(x, ty + fy * s, x + sw, ty + fy * s));
  stroke(0, 140); drawingContext.lineDashOffset = 4;
  [FACES.back.y, FACES.spine.y, FACES.front.y].forEach(fy => line(x, ty + fy * s, x + sw, ty + fy * s));
  drawingContext.setLineDash([]);
  pop();
  // labels
  push(); fill('#3b362f'); noStroke(); textFont('DM Mono'); textSize(11); textAlign(LEFT, CENTER);
  const lx = x + sw + 16;
  const lab = (f, t, sub) => { const cy = ty + (FACES[f].y + FACES[f].h / 2) * s; text(t, lx, cy - (sub ? 7 : 0)); if (sub) { fill('#8a8276'); text(sub, lx, cy + 8); fill('#3b362f'); } };
  lab('flap', 'FLAP  3/8"', 'close-cover copy, staple');
  lab('back', 'BACK  1 3/4"', 'prints upside down · striker');
  lab('spine', 'SPINE  3/16"', null);
  lab('front', 'FRONT  1 3/4"', 'bottom 3/8" hides under flap');
  textAlign(CENTER, TOP); text('1 1/2"', x + sw / 2, y + sh + 10);
  fill('#8a8276'); text('trim — solid · fold — dashed · 1/8" bleed', x + sw / 2, y + sh + 26);
  pop();
}

function drawBoard(ci) {
  const c = CONCEPTS[ci];
  // header
  push(); noStroke(); fill('#6d675d'); textFont('DM Mono'); textSize(12); textAlign(LEFT, BASELINE);
  tracked(window, `GLORIA · MATCHBOOK STUDIES · ${String(ci + 1).padStart(2, '0')} / ${String(CONCEPTS.length).padStart(2, '0')}`, 60, 62, 0.12, 'left');
  fill('#22201c'); textFont('Playfair Display'); textStyle(ITALIC); textSize(54); text(c.title, 56, 124); textStyle(NORMAL);
  fill('#4a453d'); textFont('Space Grotesk'); textSize(16); textLeading(23);
  text(c.blurb, 60, 148, 900, 80);
  pop();

  // palette swatches
  const sw = [c.paper, c.ink, c.accent, c.heads].filter((v, i, a) => a.indexOf(v) === i);
  push(); textFont('DM Mono'); textSize(11); textAlign(LEFT, CENTER);
  sw.forEach((col, i) => { const sx = 1060 + i * 120; stroke(0, 40); fill(col); circle(sx + 12, 104, 24); noStroke(); fill('#4a453d'); text(col.toUpperCase(), sx + 30, 104); });
  fill('#6d675d'); text(`Type: ${c.fonts}`, 1060, 140); text(`Print: ${c.print}`, 1060, 160, 500);
  pop();

  const s = 190, y0 = 270;
  mockClosed(closedFront[ci], 70, y0 + 40, s, -0.03);
  mockClosed(closedBack[ci], 400, y0 + 70, s, 0.025);
  mockOpen(ci, 740, y0 - 20, 182);
  drawStripDiagram(ci, 1130, y0 - 20, 150);

  push(); noStroke(); fill('#6d675d'); textFont('DM Mono'); textSize(11); textAlign(CENTER, TOP);
  text('FRONT', 70 + W * s / 2, y0 + 40 + PANEL * s + 26);
  text('BACK', 400 + W * s / 2, y0 + 70 + PANEL * s + 26);
  text('OPEN · 20 STRIKE', 740 + W * 182 / 2, y0 - 20 + (PANEL * 2 + SPINE) * 182 + 18);
  textAlign(LEFT, BASELINE); fill('#8a8276');
  text('Approximate 20-strike dieline. Place art on your printer\'s template before ordering. Glow and grain are screen previews only.', 60, height - 34);
  pop();
}

function drawOverview() {
  push(); noStroke(); fill('#6d675d'); textFont('DM Mono'); textSize(12); textAlign(LEFT, BASELINE);
  tracked(window, `GLORIA · MATCHBOOK STUDIES · ${CONFIG.street.toUpperCase()}, ${CONFIG.hood.toUpperCase()}`, 60, 62, 0.12, 'left');
  fill('#22201c'); textFont('Playfair Display'); textStyle(ITALIC); textSize(54); text('Five matchbooks for Gloria', 56, 124); textStyle(NORMAL);
  pop();
  const s = 168, gap = (width - 120 - CONCEPTS.length * W * s) / (CONCEPTS.length - 1);
  CONCEPTS.forEach((c, i) => {
    const x = 60 + i * (W * s + gap);
    mockClosed(closedFront[i], x, 230 + (i % 2) * 18, s, (i % 2 ? 1 : -1) * 0.025);
    mockClosed(closedBack[i], x, 580 + (i % 2) * 18, s * 0.8, (i % 2 ? -1 : 1) * 0.02);
    push(); noStroke(); fill('#22201c'); textFont('Space Grotesk'); textStyle(BOLD); textSize(15); textAlign(LEFT, TOP);
    text(`${i + 1}. ${c.title}`, x, 870); textStyle(NORMAL); fill('#6d675d'); textFont('DM Mono'); textSize(11);
    text(c.print, x, 892, W * s + 10, 60);
    pop();
  });
}
