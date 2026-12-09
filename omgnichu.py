import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Little Heart Catcher ♡",
    page_icon="💖",
    layout="centered",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 1rem;
            max-width: 580px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

html_game = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<style>
  * { box-sizing: border-box; user-select: none; -webkit-tap-highlight-color: transparent; }
  body {
    margin: 0;
    padding: 0;
    display: flex;
    justify-content: center;
    align-items: center;
    background: transparent;
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
  }
  canvas {
    border-radius: 22px;
    box-shadow: 0 12px 30px rgba(255, 77, 141, 0.22);
    cursor: pointer;
    max-width: 100%;
    height: auto;
  }
</style>
</head>
<body>
<canvas id="gameCanvas" width="520" height="640"></canvas>

<script>
const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");

const W = canvas.width;
const H = canvas.height;
const TARGET_HEARTS = 25;

const FINAL_MESSAGE = "ur literally my favourite person UGHHHHH why are u so cool 😡😡 my pookie wookie scrunkly little goofball i wanna bite ur facee eyoeioeoe i lobe u so muchhieie";

const BG_COLOR = "#FFF0F5";
const CARD_BG = "#FFFFFF";
const PINK_DARK = "#FF4D8D";
const PINK_SOFT = "#FF85B3";
const PINK_PALE = "#FFC2D9";
const TEXT_COLOR = "#5C162E";
const ACCENT_GOLD = "#FFB703";

let tick = 0;
let score = 0;
let combo = 0;
let lastCatchTick = -999;
let shakeTimer = 0;
let endTick = 0;
let state = "start";
let endTimer = null;

function randRange(min, max) {
  return Math.random() * (max - min) + min;
}
function randInt(min, max) {
  return Math.floor(randRange(min, max + 1));
}
function choice(arr) {
  return arr[Math.floor(Math.random() * arr.length)];
}

function getPhase() {
  if (score < 8) return 1;
  if (score < 17) return 2;
  return 3;
}

function wrapText(text, maxWidth) {
  const words = text.split(" ");
  const lines = [];
  let current = "";
  for (const word of words) {
    const test = current ? current + " " + word : word;
    if (ctx.measureText(test).width <= maxWidth) {
      current = test;
    } else {
      if (current) lines.push(current);
      current = word;
    }
  }
  if (current) lines.push(current);
  return lines;
}

class FloatingHeart {
  constructor() {
    this.reset(true);
  }
  reset(initial = false) {
    this.x = randRange(25, W - 25);
    this.y = initial ? randRange(40, H + 40) : H + 25;
    this.speed = randRange(1.0, 2.2);
    this.size = randRange(12, 20);
    this.color = choice([PINK_SOFT, PINK_PALE, "#FF9EBB", "#FFD6E5"]);
    this.phase = randRange(0, Math.PI * 2);
    this.drift = randRange(0.6, 1.5);
  }
  update() {
    this.y -= this.speed;
    this.x += Math.sin(tick * 0.04 + this.phase) * this.drift * 0.35;
    if (this.y < -30) this.reset(false);
  }
  draw() {
    const pulse = 1.0 + 0.14 * Math.sin(tick * 0.08 + this.phase);
    const sz = Math.max(9, Math.round(this.size * pulse));
    ctx.save();
    ctx.fillStyle = this.color;
    ctx.font = "bold " + sz + "px Helvetica, Arial, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("♥", this.x, this.y);
    ctx.restore();
  }
}

class CatchableHeart {
  constructor() {
    this.color = choice(["#FF3377", "#FF5C93", "#E63973"]);
    this.relocate();
  }
  relocate() {
    const phase = getPhase();
    this.age = 0;
    this.radius = phase === 1 ? 26 : phase === 2 ? 22 : 19;
    this.maxAge = phase === 1 ? 115 : phase === 2 ? 85 : 68;
    this.x = randInt(65, W - 65);
    this.y = randInt(160, H - 90);

    const speed = phase === 1 ? 0.6 : phase === 2 ? 2.1 : 3.4;
    const angle = randRange(0, Math.PI * 2);
    this.vx = Math.cos(angle) * speed;
    this.vy = Math.sin(angle) * speed;
  }
  update() {
    this.age += 1;
    this.x += this.vx;
    this.y += this.vy;

    const minX = 55, maxX = W - 55, minY = 150, maxY = H - 65;
    if (this.x < minX) { this.x = minX; this.vx *= -1; }
    if (this.x > maxX) { this.x = maxX; this.vx *= -1; }
    if (this.y < minY) { this.y = minY; this.vy *= -1; }
    if (this.y > maxY) { this.y = maxY; this.vy *= -1; }

    if (this.age >= this.maxAge) {
      combo = 0;
      this.relocate();
    }
  }
  contains(px, py) {
    return Math.hypot(px - this.x, py - this.y) <= this.radius + 14;
  }
  draw() {
    const beat = 1.0 + 0.14 * Math.sin(this.age * 0.22);
    const r = this.radius * beat;
    const fontSz = Math.round(r * 1.35);

    const lifeRatio = Math.max(0, 1 - this.age / this.maxAge);
    ctx.save();
    ctx.strokeStyle = "rgba(255, 77, 141, 0.35)";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(this.x, this.y, r + 9, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * lifeRatio);
    ctx.stroke();

    ctx.fillStyle = "#FFE3EE";
    ctx.beginPath();
    ctx.arc(this.x, this.y, r + 4, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = this.color;
    ctx.font = "bold " + fontSz + "px Helvetica, Arial, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("❤", this.x, this.y + 1);
    ctx.restore();
  }
}

class DecoyHeart {
  constructor() {
    this.radius = 20;
    this.relocate();
  }
  relocate() {
    this.age = 0;
    this.maxAge = randInt(95, 135);
    this.x = randInt(65, W - 65);
    this.y = randInt(160, H - 90);
    const angle = randRange(0, Math.PI * 2);
    const spd = randRange(1.8, 3.0);
    this.vx = Math.cos(angle) * spd;
    this.vy = Math.sin(angle) * spd;
  }
  update() {
    this.age += 1;
    this.x += this.vx;
    this.y += this.vy;
    const minX = 55, maxX = W - 55, minY = 150, maxY = H - 65;
    if (this.x < minX) { this.x = minX; this.vx *= -1; }
    if (this.x > maxX) { this.x = maxX; this.vx *= -1; }
    if (this.y < minY) { this.y = minY; this.vy *= -1; }
    if (this.y > maxY) { this.y = maxY; this.vy *= -1; }

    if (this.age >= this.maxAge) {
      this.relocate();
    }
  }
  contains(px, py) {
    return Math.hypot(px - this.x, py - this.y) <= this.radius + 10;
  }
  draw() {
    const wobble = Math.sin(this.age * 0.25) * 0.15;
    ctx.save();
    ctx.translate(this.x, this.y);
    ctx.rotate(wobble);
    ctx.fillStyle = "rgba(120, 90, 110, 0.12)";
    ctx.beginPath();
    ctx.arc(0, 0, this.radius + 3, 0, Math.PI * 2);
    ctx.fill();

    ctx.font = "26px Helvetica, Arial, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("💔", 0, 1);
    ctx.restore();
  }
}

class SparkleBurst {
  constructor(x, y, symbols, colors) {
    const syms = symbols || ["✦", "♥", "♡", "✧"];
    const cols = colors || [PINK_DARK, PINK_SOFT, ACCENT_GOLD, "#FF70A6"];
    this.particles = [];
    for (let i = 0; i < 9; i++) {
      const angle = ((Math.PI * 2) / 9) * i + randRange(-0.2, 0.2);
      const speed = randRange(2.2, 5.0);
      this.particles.push({
        x: x,
        y: y,
        vx: Math.cos(angle) * speed,
        vy: Math.sin(angle) * speed,
        sym: choice(syms),
        color: choice(cols),
        size: randInt(13, 19),
      });
    }
    this.life = 26;
  }
  update() {
    this.life -= 1;
    for (const p of this.particles) {
      p.x += p.vx;
      p.y += p.vy;
      p.vx *= 0.94;
      p.vy *= 0.94;
    }
    return this.life > 0;
  }
  draw() {
    ctx.save();
    ctx.globalAlpha = Math.max(0, this.life / 26);
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    for (const p of this.particles) {
      ctx.fillStyle = p.color;
      ctx.font = "bold " + p.size + "px Helvetica, Arial, sans-serif";
      ctx.fillText(p.sym, p.x, p.y);
    }
    ctx.restore();
  }
}

class FloatingPopText {
  constructor(x, y, text, color) {
    this.x = x;
    this.y = y;
    this.text = text;
    this.color = color;
    this.life = 32;
  }
  update() {
    this.y -= 1.2;
    this.life -= 1;
    return this.life > 0;
  }
  draw() {
    ctx.save();
    ctx.globalAlpha = Math.max(0, this.life / 32);
    ctx.fillStyle = this.color;
    ctx.font = "bold 16px Helvetica, Arial, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(this.text, this.x, this.y);
    ctx.restore();
  }
}

class FinaleKiss {
  constructor(x, y) {
    this.x = (x !== undefined && x !== null) ? x : randRange(75, W - 75);
    this.y = (y !== undefined && y !== null) ? y : randRange(430, 520);
    this.vy = randRange(0.9, 1.8);
    this.phase = randRange(0, Math.PI * 2);
    this.sym = choice(["💋", "💕", "💖", "✨", "🥰"]);
    this.size = randInt(18, 25);
    this.life = 75;
  }
  update() {
    this.y -= this.vy;
    this.x += Math.sin(tick * 0.07 + this.phase) * 0.9;
    this.life -= 1;
    return this.life > 0;
  }
  draw() {
    ctx.save();
    ctx.globalAlpha = Math.min(1, this.life / 25);
    ctx.font = this.size + "px Helvetica, Arial, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(this.sym, this.x, this.y);
    ctx.restore();
  }
}

const bgHearts = Array.from({ length: 24 }, function() { return new FloatingHeart(); });
let bursts = [];
let popTexts = [];
let finaleKisses = [];
let targetHeart = null;
let decoys = [];

const startBtn = { x1: W / 2 - 95, y1: 395, x2: W / 2 + 95, y2: 443 };
const replayBtn = { x1: W / 2 - 90, y1: 492, x2: W / 2 + 90, y2: 538 };

function drawRoundRect(x, y, w, h, r, fill, stroke, lineWidth) {
  ctx.save();
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
  if (fill) {
    ctx.fillStyle = fill;
    ctx.fill();
  }
  if (stroke) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = lineWidth || 2;
    ctx.stroke();
  }
  ctx.restore();
}

function syncDecoys() {
  const phase = getPhase();
  const desired = phase === 1 ? 0 : phase === 2 ? 1 : 2;
  while (decoys.length < desired) {
    decoys.push(new DecoyHeart());
  }
}

function startGame() {
  if (endTimer) {
    clearTimeout(endTimer);
    endTimer = null;
  }
  state = "playing";
  score = 0;
  combo = 0;
  decoys = [];
  finaleKisses = [];
  targetHeart = new CatchableHeart();
}

function showEndScreen() {
  state = "won";
  endTick = 0;
  targetHeart = null;
  decoys = [];
  for (let i = 0; i < 6; i++) {
    bursts.push(new SparkleBurst(randInt(100, W - 100), randInt(140, H - 170), ["💖", "💋", "✦", "♥"]));
  }
  for (let i = 0; i < 8; i++) {
    finaleKisses.push(new FinaleKiss());
  }
}

function getCanvasPos(evt) {
  const rect = canvas.getBoundingClientRect();
  return {
    x: (evt.clientX - rect.left) * (W / rect.width),
    y: (evt.clientY - rect.top) * (H / rect.height),
  };
}

function inside(pt, box) {
  return pt.x >= box.x1 && pt.x <= box.x2 && pt.y >= box.y1 && pt.y <= box.y2;
}

canvas.addEventListener("pointerdown", function(evt) {
  const pt = getCanvasPos(evt);

  if (state === "start") {
    if (inside(pt, startBtn)) {
      bursts.push(new SparkleBurst(pt.x, pt.y));
      startGame();
    }
  } else if (state === "playing" && targetHeart) {
    if (targetHeart.contains(pt.x, pt.y)) {
      score += 1;
      if (tick - lastCatchTick <= 65) {
        combo += 1;
      } else {
        combo = 1;
      }
      lastCatchTick = tick;

      bursts.push(new SparkleBurst(targetHeart.x, targetHeart.y));
      const label = combo >= 3 ? "+1 ♥ (" + combo + "x streak!)" : "+1 ♥";
      popTexts.push(new FloatingPopText(targetHeart.x, targetHeart.y - 18, label, PINK_DARK));

      if (score >= TARGET_HEARTS) {
        targetHeart = null;
        decoys = [];
        endTimer = setTimeout(showEndScreen, 280);
      } else {
        syncDecoys();
        targetHeart.relocate();
      }
      return;
    }

    for (const d of decoys) {
      if (d.contains(pt.x, pt.y)) {
        score = Math.max(0, score - 1);
        combo = 0;
        shakeTimer = 14;
        bursts.push(new SparkleBurst(d.x, d.y, ["💔", "×", "•"], ["#7A4458", "#A36A80"]));
        popTexts.push(new FloatingPopText(d.x, d.y - 16, "Oops! -1 ♥", "#8A2846"));
        d.relocate();
        break;
      }
    }
  } else if (state === "won") {
    if (inside(pt, replayBtn)) {
      bursts.push(new SparkleBurst(pt.x, pt.y));
      startGame();
    } else {
      bursts.push(new SparkleBurst(pt.x, pt.y, ["💋", "💖", "✦", "♥"]));
      finaleKisses.push(new FinaleKiss(pt.x, pt.y));
    }
  }
});

function drawStartScreen() {
  drawRoundRect(50, 135, W - 100, 340, 22, CARD_BG, PINK_PALE, 3);

  ctx.save();
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";

  const beat = 1 + 0.1 * Math.sin(tick * 0.1);
  ctx.fillStyle = PINK_DARK;
  ctx.font = "bold " + Math.round(52 * beat) + "px Helvetica, Arial, sans-serif";
  ctx.fillText("♡", W / 2, 198);

  ctx.fillStyle = TEXT_COLOR;
  ctx.font = "bold 22px Helvetica, Arial, sans-serif";
  ctx.fillText("Catch the Little Hearts", W / 2, 260);

  ctx.fillStyle = "#8A3B56";
  ctx.font = "14px Helvetica, Arial, sans-serif";
  ctx.fillText("Catch " + TARGET_HEARTS + " moving hearts to unlock", W / 2, 302);
  ctx.fillText("your secret love note!", W / 2, 323);

  ctx.fillStyle = PINK_DARK;
  ctx.font = "bold 13px Helvetica, Arial, sans-serif";
  ctx.fillText("Watch out for 💔 decoys — they steal a heart!", W / 2, 356);
  ctx.restore();

  drawRoundRect(
    startBtn.x1, startBtn.y1,
    startBtn.x2 - startBtn.x1, startBtn.y2 - startBtn.y1,
    13, PINK_DARK
  );

  ctx.save();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "bold 15px Helvetica, Arial, sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("Start Challenge ♥", W / 2, (startBtn.y1 + startBtn.y2) / 2);
  ctx.restore();
}

function drawPlayingScreen() {
  const phase = getPhase();
  const phaseLabel = phase === 1 ? "Level 1 · Sweet" : phase === 2 ? "Level 2 · Tricky" : "Level 3 · Speedy!";

  drawRoundRect(30, 20, W - 60, 62, 16, CARD_BG, PINK_PALE, 2);

  ctx.save();
  ctx.textBaseline = "middle";
  ctx.fillStyle = TEXT_COLOR;
  ctx.font = "bold 15px Helvetica, Arial, sans-serif";
  ctx.textAlign = "left";
  ctx.fillText("Hearts: " + score + " / " + TARGET_HEARTS, 52, 51);

  ctx.fillStyle = PINK_DARK;
  ctx.font = "bold 13px Helvetica, Arial, sans-serif";
  ctx.textAlign = "right";
  ctx.fillText(phaseLabel, W - 52, 51);
  ctx.restore();

  const bx1 = 55, by1 = 95, bw = W - 110, bh = 16;
  drawRoundRect(bx1, by1, bw, bh, 8, "#FFE3EE", PINK_PALE, 1);
  const ratio = Math.min(1, score / TARGET_HEARTS);
  if (ratio > 0) {
    drawRoundRect(bx1, by1, Math.max(12, bw * ratio), bh, 8, PINK_DARK);
  }

  for (const d of decoys) {
    d.draw();
  }
  if (targetHeart) {
    targetHeart.draw();
  }
}

function drawEndScreen() {
  endTick += 1;
  drawRoundRect(34, 72, W - 68, 488, 24, CARD_BG, PINK_DARK, 3);

  const orbitAngle = endTick * 0.06;
  const orbitRx = 46;
  const orbitRy = 14;
  const cx = W / 2;
  const cy = 142;

  const h1x = cx + Math.cos(orbitAngle) * orbitRx;
  const h1y = cy + Math.sin(orbitAngle) * orbitRy;
  const h2x = cx + Math.cos(orbitAngle + Math.PI) * orbitRx;
  const h2y = cy + Math.sin(orbitAngle + Math.PI) * orbitRy;

  const beat = 1.0 + 0.14 * Math.sin(endTick * 0.13);
  const mainHeartSz = Math.round(50 * beat);

  ctx.save();
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";

  ctx.fillStyle = "rgba(255, 133, 179, 0.22)";
  ctx.beginPath();
  ctx.arc(cx, cy, 38 * beat, 0, Math.PI * 2);
  ctx.fill();

  ctx.font = mainHeartSz + "px Helvetica, Arial, sans-serif";
  ctx.fillText("💖", cx, cy);

  ctx.font = "20px Helvetica, Arial, sans-serif";
  ctx.fillText("💗", h1x, h1y);
  ctx.fillText("💓", h2x, h2y);

  drawRoundRect(W / 2 - 92, 190, 184, 26, 13, "#FFE3EE");
  ctx.fillStyle = PINK_DARK;
  ctx.font = "bold 11px Helvetica, Arial, sans-serif";
  ctx.fillText("25 / 25 HEARTS UNLOCKED", W / 2, 203);

  const msgFloat = Math.sin(endTick * 0.08) * 3;
  ctx.fillStyle = PINK_DARK;
  ctx.font = "bold 17px Helvetica, Arial, sans-serif";
  const lines = wrapText(FINAL_MESSAGE, W - 115);
  const lineHeight = 24;
  const startY = 246 + msgFloat;
  lines.forEach(function(line, idx) {
    ctx.fillText(line, W / 2, startY + idx * lineHeight);
  });

  const afterMsgY = startY + lines.length * lineHeight + 12;
  const kissScale = 1 + 0.14 * Math.sin(endTick * 0.16);
  ctx.font = Math.round(22 * kissScale) + "px Helvetica, Arial, sans-serif";
  ctx.fillText("🧸 💋 🥰", W / 2, afterMsgY);

  ctx.fillStyle = TEXT_COLOR;
  ctx.font = "12px Helvetica, Arial, sans-serif";
  ctx.fillText("Tap anywhere for extra kisses & sparkles ♡", W / 2, afterMsgY + 30);
  ctx.restore();

  drawRoundRect(
    replayBtn.x1, replayBtn.y1,
    replayBtn.x2 - replayBtn.x1, replayBtn.y2 - replayBtn.y1,
    13, PINK_SOFT
  );

  ctx.save();
  ctx.fillStyle = "#FFFFFF";
  ctx.font = "bold 14px Helvetica, Arial, sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("Play Again ♡", W / 2, (replayBtn.y1 + replayBtn.y2) / 2);
  ctx.restore();
}

function loop() {
  tick += 1;

  ctx.save();
  if (shakeTimer > 0) {
    shakeTimer -= 1;
    ctx.translate(randRange(-5, 5), randRange(-5, 5));
  }

  ctx.fillStyle = BG_COLOR;
  ctx.fillRect(0, 0, W, H);

  for (const h of bgHearts) {
    h.update();
    h.draw();
  }

  if (state === "start") {
    drawStartScreen();
  } else if (state === "playing") {
    if (targetHeart) targetHeart.update();
    for (const d of decoys) d.update();
    drawPlayingScreen();
  } else if (state === "won") {
    drawEndScreen();
    if (tick % 24 === 0) {
      finaleKisses.push(new FinaleKiss());
    }
    if (tick % 36 === 0) {
      bursts.push(new SparkleBurst(randInt(80, W - 80), randInt(130, H - 150), ["💖", "💋", "✦", "♥"]));
    }
  }

  finaleKisses = finaleKisses.filter(function(k) {
    const alive = k.update();
    k.draw();
    return alive;
  });

  bursts = bursts.filter(function(b) {
    const alive = b.update();
    b.draw();
    return alive;
  });

  popTexts = popTexts.filter(function(t) {
    const alive = t.update();
    t.draw();
    return alive;
  });

  ctx.restore();
  requestAnimationFrame(loop);
}

loop();
</script>
</body>
</html>
"""

components.html(html_game, height=670, scrolling=False)

st.markdown(
    """
    <style>
        .block-container {
            padding-bottom: 190px;
        }
        .bottom-dock {
            position: fixed;
            left: 0;
            right: 0;
            bottom: 0;
            z-index: 99999;
            background: rgba(25, 12, 20, 0.96);
            backdrop-filter: blur(10px);
            border-top: 2px solid #FF85B3;
            padding: 10px 16px 14px;
            box-shadow: 0 -8px 24px rgba(0, 0, 0, 0.25);
        }
        .bottom-dock-inner {
            max-width: 580px;
            margin: 0 auto;
        }
        .dock-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            color: #FFF0F5;
            font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
            margin-bottom: 8px;
            gap: 10px;
        }
        .dock-title {
            font-size: 14px;
            font-weight: 700;
            margin: 0;
            color: #FFFFFF;
        }
        .dock-sub {
            font-size: 12px;
            color: #FFC2D9;
            margin: 0;
        }
        .dock-link {
            font-size: 12px;
            color: #FF85B3;
            text-decoration: none;
            font-weight: 600;
            white-space: nowrap;
        }
        .dock-link:hover {
            text-decoration: underline;
        }
        .dock-player {
            width: 100%;
            height: 110px;
            border: 0;
            border-radius: 12px;
        }
    </style>

    <div class="bottom-dock">
      <div class="bottom-dock-inner">
        <div class="dock-header">
          <div>
            <p class="dock-title