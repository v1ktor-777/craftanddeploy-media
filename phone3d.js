// Craft & Deploy · 3D hero phone (three.js). Falls back to the CSS phone if anything fails.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const host = document.getElementById('hph');
const box = host && host.querySelector('.iph');
if (!host || !box) throw new Error('no hero');

const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const W = 0.72, H = 1.5, D = 0.078, R = 0.118;           // body (world units)
const SW = 0.664, SH = 1.444, SR = 0.094;                 // screen
const FONT = '-apple-system, BlinkMacSystemFont, "SF Pro Display", Onest, sans-serif';

/* ---------- renderer ---------- */
const canvas = document.createElement('canvas');
canvas.className = 'p3d';
host.querySelector('.shk').appendChild(canvas);
const DPR = Math.min(devicePixelRatio || 1, innerWidth <= 734 ? 1.5 : 2);
const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: DPR < 2, powerPreference: 'default' });
renderer.setPixelRatio(DPR);
let dead = false;
canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); dead = true; document.body.classList.remove('has3d'); });
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
const key = new THREE.DirectionalLight(0xffffff, 1.6); key.position.set(-2, 3, 4); scene.add(key);
const rim = new THREE.DirectionalLight(0xffe2b8, 1.2); rim.position.set(3, 1, -2); scene.add(rim);

const camera = new THREE.PerspectiveCamera(24, 1, 0.1, 50);
camera.position.set(0, 0, 4.9);

/* ---------- helpers ---------- */
function rr(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  return s;
}
function flatUV(g) {
  g.computeBoundingBox(); const b = g.boundingBox, p = g.attributes.position, uv = [];
  for (let i = 0; i < p.count; i++) uv.push((p.getX(i) - b.min.x) / (b.max.x - b.min.x), (p.getY(i) - b.min.y) / (b.max.y - b.min.y));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); return g;
}
const ctx2 = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };

/* ---------- phone body ---------- */
const phone = new THREE.Group(); scene.add(phone);
const bevel = 0.016;
const frameMat = new THREE.MeshPhysicalMaterial({ color: 0xc9c3b8, metalness: 1, roughness: 0.26, clearcoat: 0.6, clearcoatRoughness: 0.2, envMapIntensity: 1.25 });
const bodyG = new THREE.ExtrudeGeometry(rr(W - bevel * 2, H - bevel * 2, R - bevel), { depth: D - bevel * 2, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 8, curveSegments: 28 });
bodyG.translate(0, 0, -(D - bevel * 2) / 2);
phone.add(new THREE.Mesh(bodyG, frameMat));

// front black glass
const glassMat = new THREE.MeshPhysicalMaterial({ color: 0x050505, metalness: 0, roughness: 0.04, clearcoat: 1, clearcoatRoughness: 0.03, envMapIntensity: 1.4 });
const front = new THREE.Mesh(new THREE.ShapeGeometry(rr(W - 0.022, H - 0.022, R - 0.012), 28), glassMat);
front.position.z = D / 2 + 0.0008; phone.add(front);

// screen (emissive canvas + glossy reflections)
const TW = 640, TH = Math.round(640 * SH / SW);
const [scv, sx] = ctx2(TW, TH);
const tex = new THREE.CanvasTexture(scv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
const screenMat = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveMap: tex, roughness: 0.07, metalness: 0, envMapIntensity: 0.55 });
const screen = new THREE.Mesh(flatUV(new THREE.ShapeGeometry(rr(SW, SH, SR), 28)), screenMat);
screen.position.z = D / 2 + 0.0016; phone.add(screen);

// back frosted glass + camera plateau
const backMat = new THREE.MeshPhysicalMaterial({ color: 0xd9d2c6, metalness: 0.1, roughness: 0.55, clearcoat: 0.3, envMapIntensity: 0.9 });
const back = new THREE.Mesh(new THREE.ShapeGeometry(rr(W - 0.024, H - 0.024, R - 0.012), 28), backMat);
back.rotation.y = Math.PI; back.position.z = -D / 2 - 0.0008; phone.add(back);

const plat = new THREE.Mesh(new THREE.ExtrudeGeometry(rr(0.31, 0.32, 0.075), { depth: 0.012, bevelEnabled: true, bevelThickness: 0.006, bevelSize: 0.006, bevelSegments: 4, curveSegments: 20 }),
  new THREE.MeshPhysicalMaterial({ color: 0xcfc8bb, metalness: 0.2, roughness: 0.18, clearcoat: 1 }));
plat.rotation.y = Math.PI; plat.position.set(W / 2 - 0.2, H / 2 - 0.2, -D / 2 - 0.001); phone.add(plat);
const ringMat = new THREE.MeshPhysicalMaterial({ color: 0x8d877d, metalness: 1, roughness: 0.22 });
const lensMat = new THREE.MeshPhysicalMaterial({ color: 0x07070a, metalness: 0.2, roughness: 0.02, clearcoat: 1, envMapIntensity: 2 });
[[-0.065, 0.07], [-0.065, -0.075], [0.075, 0]].forEach(([lx, ly]) => {
  const g = new THREE.Group();
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(0.058, 0.06, 0.03, 40), ringMat); ring.rotation.x = Math.PI / 2; g.add(ring);
  const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.044, 0.044, 0.032, 40), lensMat); lens.rotation.x = Math.PI / 2; lens.position.z = -0.001; g.add(lens);
  g.position.set(W / 2 - 0.2 - lx, H / 2 - 0.2 + ly, -D / 2 - 0.03); phone.add(g);
});
const flash = new THREE.Mesh(new THREE.CircleGeometry(0.018, 24), new THREE.MeshStandardMaterial({ color: 0xf2e6c9, roughness: 0.3 }));
flash.rotation.y = Math.PI; flash.position.set(W / 2 - 0.2 - 0.075, H / 2 - 0.2 + 0.1, -D / 2 - 0.021); phone.add(flash);

// side buttons
const btnMat = frameMat;
const addBtn = (x, y, h) => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.012, h, 0.03), btnMat); m.position.set(x, y, 0); phone.add(m); };
addBtn(W / 2 + 0.004, 0.22, 0.2);                   // power
addBtn(-W / 2 - 0.004, 0.36, 0.07);                 // action
addBtn(-W / 2 - 0.004, 0.2, 0.13); addBtn(-W / 2 - 0.004, 0.03, 0.13); // volume

/* ---------- screen drawing ---------- */
function rrect(c, x, y, w, h, r) { c.beginPath(); c.roundRect ? c.roundRect(x, y, w, h, r) : c.rect(x, y, w, h); }
function wrap(c, text, x, y, maxW, lh) {
  const words = text.split(' '); let line = '';
  for (const w of words) { const t = line ? line + ' ' + w : w; if (c.measureText(t).width > maxW && line) { c.fillText(line, x, y); y += lh; line = w; } else line = t; }
  c.fillText(line, x, y); return y;
}
const HANDSET = new Path2D('M6.62 10.79a15.05 15.05 0 006.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1C10.61 21 3 13.39 3 4c0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z');
const HANGUP = new Path2D('M12 9c-1.6 0-3.15.25-4.6.72v3.1c0 .39-.23.74-.56.9-.98.49-1.87 1.12-2.66 1.85-.18.18-.43.28-.7.28-.28 0-.53-.11-.71-.29L.29 13.08a.996.996 0 010-1.41C3.34 8.78 7.46 7 12 7s8.66 1.78 11.71 4.67c.18.18.29.43.29.71 0 .28-.11.53-.29.71l-2.48 2.48c-.18.18-.43.29-.71.29-.27 0-.52-.11-.7-.28a11.27 11.27 0 00-2.67-1.85.996.996 0 01-.56-.9v-3.1C15.15 9.25 13.6 9 12 9z');

function wall(c, dim) {
  const g = c.createLinearGradient(0, 0, TW * 0.5, TH);
  g.addColorStop(0, '#28264f'); g.addColorStop(0.45, '#6d3f73'); g.addColorStop(1, '#e0875a');
  c.fillStyle = g; c.fillRect(0, 0, TW, TH);
  let r = c.createRadialGradient(TW * 0.2, TH * 0.1, 0, TW * 0.2, TH * 0.1, TW * 0.95);
  r.addColorStop(0, 'rgba(255,217,163,.95)'); r.addColorStop(1, 'rgba(255,217,163,0)'); c.fillStyle = r; c.fillRect(0, 0, TW, TH);
  r = c.createRadialGradient(TW * 0.9, TH * 0.85, 0, TW * 0.9, TH * 0.85, TW * 0.9);
  r.addColorStop(0, 'rgba(255,126,77,.9)'); r.addColorStop(1, 'rgba(255,126,77,0)'); c.fillStyle = r; c.fillRect(0, 0, TW, TH);
  if (dim) { c.fillStyle = `rgba(10,8,20,${dim})`; c.fillRect(0, 0, TW, TH); }
}
function chrome(c, dark) {
  c.fillStyle = dark ? '#111' : '#fff';
  c.font = `600 32px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText('9:41', 66, 66);
  c.globalAlpha = 0.95; rrect(c, TW - 118, 54, 54, 25, 8); c.lineWidth = 3; c.strokeStyle = c.fillStyle; c.stroke();
  rrect(c, TW - 113, 59, 36, 15, 4); c.fill(); c.globalAlpha = 1;
  for (let i = 0; i < 4; i++) { rrect(c, TW - 196 + i * 14, 72 - i * 6, 9, 12 + i * 6, 3); c.fill(); }
  c.fillStyle = '#000'; rrect(c, TW / 2 - 104, 28, 208, 62, 31); c.fill();             // dynamic island
}
function circleBtn(c, x, y, r, color, icon, rot, label) {
  c.fillStyle = color; c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fill();
  if (icon) { c.save(); c.translate(x, y); c.rotate(rot || 0); const s = r * 0.95 / 24; c.scale(s, s); c.translate(-12, -12); c.fillStyle = '#fff'; c.fill(icon); c.restore(); }
  if (label) { c.fillStyle = 'rgba(255,255,255,.92)'; c.font = `500 25px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'top'; c.fillText(label, x, y + r + 16); }
}
const NOTE = {
  rem: 'Нов посетител от Google разгледа страницата „Ремонт на баня“.',
  sal: 'Нов посетител от Google разгледа страницата „Цени“.',
  res: 'Нов посетител от Google разгледа страницата „Меню“.',
  avt: 'Нов посетител от Google разгледа страницата „Смяна на масло“.',
  tra: 'Нов посетител от Google разгледа страницата „Пясък и баластра“.',
  dr: 'Нов посетител от Google разгледа страницата „Услуги“.'
};
let BIZ = 'rem';
const SCREENS = {
  lock(c, t, extra) {
    wall(c, 0); chrome(c);
    c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'alphabetic';
    c.font = `500 31px ${FONT}`; c.globalAlpha = 0.92; c.fillText(new Intl.DateTimeFormat('bg-BG', { weekday: 'long', day: 'numeric', month: 'long' }).format(new Date()), TW / 2, 250); c.globalAlpha = 1;
    c.font = `600 196px ${FONT}`; c.fillText('9:41', TW / 2, 435);
    const n = extra.note || 0;
    if (n > 0) {
      const y = 650 - (1 - n) * 40; c.globalAlpha = n;
      c.fillStyle = 'rgba(255,255,255,.72)'; rrect(c, 28, y, TW - 56, 210, 44); c.fill();
      const ig = c.createLinearGradient(54, y + 30, 136, y + 112); ig.addColorStop(0, '#6e56ff'); ig.addColorStop(1, '#ff8a3d');
      c.fillStyle = ig; rrect(c, 54, y + 30, 82, 82, 20); c.fill();
      c.fillStyle = '#fff'; c.font = `700 40px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('&', 95, y + 73);
      c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillStyle = '#111'; c.font = `600 29px ${FONT}`; c.fillText('Отчет на сайта', 160, y + 58);
      c.textAlign = 'right'; c.fillStyle = 'rgba(0,0,0,.5)'; c.font = `400 25px ${FONT}`; c.fillText('сега', TW - 58, y + 58);
      c.textAlign = 'left'; c.fillStyle = '#1d1d1f'; c.font = `400 26px ${FONT}`;
      wrap(c, NOTE[extra.biz] || NOTE.rem, 160, y + 98, TW - 220, 34);
      c.globalAlpha = 1;
    }
    c.fillStyle = 'rgba(255,255,255,.9)'; rrect(c, TW / 2 - 110, TH - 34, 220, 10, 5); c.fill();
  },
  call(c, t) {
    wall(c, 0.5); chrome(c);
    c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'alphabetic';
    c.globalAlpha = 0.72; c.font = `400 29px ${FONT}`; c.fillText('мобилен · от сайта', TW / 2, 300); c.globalAlpha = 1;
    c.font = `500 74px ${FONT}`; c.fillText('Нов клиент', TW / 2, 390);
    const by = TH - 250, pulse = (t * 1.1) % 1;
    c.strokeStyle = `rgba(52,199,89,${0.7 * (1 - pulse)})`; c.lineWidth = 6; c.beginPath(); c.arc(TW - 165, by, 74 + pulse * 40, 0, Math.PI * 2); c.stroke();
    circleBtn(c, 165, by, 74, '#ff3b30', HANGUP, 0, 'Откажи');
    circleBtn(c, TW - 165, by, 74, '#34c759', HANDSET, Math.sin(t * 18) * 0.12, 'Вдигни');
  },
  talk(c, t, extra) {
    wall(c, 0.55); chrome(c);
    const s = Math.floor(extra.secs || 0);
    c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'alphabetic';
    c.globalAlpha = 0.72; c.font = `400 29px ${FONT}`; c.fillText('00:' + String(s % 60).padStart(2, '0'), TW / 2, 300); c.globalAlpha = 1;
    c.font = `500 74px ${FONT}`; c.fillText('Нов клиент', TW / 2, 390);
    const L = ['без звук', 'клавиатура', 'говорител', 'добави', 'видео', 'контакти'];
    L.forEach((l, i) => circleBtn(c, 130 + (i % 3) * 190, 640 + Math.floor(i / 3) * 230, 68, 'rgba(255,255,255,.17)', null, 0, l));
    circleBtn(c, TW / 2, TH - 210, 74, '#ff3b30', HANGUP, 0, '');
  }
};
const [bufA, ca] = ctx2(TW, TH);
let cur = 'lock', prev = null, fadeT = 1, talkStart = 0, lastKey = '';
function setState(k) {
  const base = k === 'note' ? 'lock' : k;
  if (base !== cur) { prev = cur; cur = base; fadeT = 0; if (base === 'talk') talkStart = performance.now(); }
  noteTarget = k === 'note' ? 1 : (base === 'lock' ? 0 : noteTarget);
}
let noteTarget = 0, note = 0;
function paint(now) {
  const t = now / 1000, secs = (now - talkStart) / 1000;
  const extra = { note, secs, biz: BIZ };
  const k = BIZ + cur + '|' + (fadeT < 1 ? fadeT.toFixed(2) : '') + '|' + note.toFixed(2) + '|' + (cur === 'talk' ? Math.floor(secs) : '') + (cur === 'call' ? Math.floor(t * 15) : '');
  if (k === lastKey) return false; lastKey = k;
  SCREENS[cur](sx, t, extra);
  if (prev && fadeT < 1) { SCREENS[prev](ca, t, { note: prev === 'lock' ? 1 : 0, secs, biz: BIZ }); sx.globalAlpha = 1 - fadeT; sx.drawImage(bufA, 0, 0); sx.globalAlpha = 1; }
  tex.needsUpdate = true; return true;
}

/* ---------- size ---------- */
let resized = true;
function resize() {
  const r = box.getBoundingClientRect();
  const w = box.offsetWidth * 1.5, h = box.offsetHeight * 1.32;
  canvas.style.width = w + 'px'; canvas.style.height = h + 'px';
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.fov = 2 * Math.atan((H * 1.32 / 2) / camera.position.z) * 180 / Math.PI * 1.0;
  camera.updateProjectionMatrix(); resized = true;
}
new ResizeObserver(resize).observe(box); resize();

/* ---------- motion ---------- */
let mx = 0, my = 0, smx = 0, smy = 0;
addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { mx = e.clientX / innerWidth - 0.5; my = e.clientY / innerHeight - 0.5; } }, { passive: true });
const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const seg = (p, a, b) => clamp((p - a) / (b - a));
let ry = Math.PI * 1.02, rx = 0.3, last = performance.now(), firstOK = false;

function loop(now) {
  if (dead) return;
  requestAnimationFrame(loop);
  const hero = window.__hero || { p: 0, state: 'lock', mob: innerWidth <= 734, vis: true };
  if (!hero.vis && firstOK) return;
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  setState(hero.state); BIZ = hero.biz || 'rem';
  if (fadeT < 1) fadeT = Math.min(1, fadeT + dt / 0.45);
  note += (noteTarget - note) * Math.min(1, dt * 7);
  const painted = paint(now);

  const p = hero.p, rise = ease(seg(p, 0, 0.34)), endM = ease(seg(p, 0.76, 0.9));
  // spin in from the back while rising, settle facing us, then turn toward the headline
  const spin = ease(seg(p, 0.1, 0.34));
  let tY = (1 - spin) * Math.PI * 1.02 - endM * (hero.mob ? 0.18 : 0.42);
  let tX = (1 - rise) * 0.32 + endM * 0.04;
  if (!RM) {
    const idle = rise >= 1 ? 1 : 0;
    tY += Math.sin(now / 1600) * 0.05 * idle;
    tX += Math.sin(now / 2100) * 0.025 * idle;
  }
  smx += (mx - smx) * Math.min(1, dt * 4); smy += (my - smy) * Math.min(1, dt * 4);
  tY += smx * 0.3; tX += smy * 0.18;
  const k = RM ? 1 : Math.min(1, dt * 7);
  ry += (tY - ry) * k; rx += (tX - rx) * k;
  const rz = hero.state === 'call' && !RM ? Math.sin(now / 22) * 0.012 * (Math.sin(now / 300) > 0 ? 1 : 0) : 0;
  const moved = Math.abs(rx - phone.rotation.x) + Math.abs(ry - phone.rotation.y) + Math.abs(rz - phone.rotation.z) > 1e-4;
  if (!moved && !painted && firstOK && !resized) return;
  resized = false;
  phone.rotation.set(rx, ry, rz);
  renderer.render(scene, camera);
  if (!firstOK) { firstOK = true; document.body.classList.add('has3d'); }
}
document.fonts && document.fonts.ready.then(() => { lastKey = ''; });
requestAnimationFrame(loop);
