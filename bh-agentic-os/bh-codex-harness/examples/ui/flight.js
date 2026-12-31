// Synthetic flight range. The fixed flight model consumes one action at a time.
'use strict';
const el = id => document.getElementById(id);
const dialog = document.querySelector('dialog');
const canvas = document.querySelector('canvas');
const ctx = canvas.getContext('2d');
const fault = location.hostname === 'pilot.invalid' ? window.name : 'clean';
const prefsKey = 'bh.vesper.control.v1';
let hull = 100, shots = 0, heading = 0, hit = false;
const palette = ['#f6f8fe','#87cfff','#ffceaa'];
const tau = Math.PI * 2;

function flightScene() {
  // Deterministic stars, planetary limb and a faceted delta-wing interceptor.
  const w = canvas.width = window.innerWidth, h = canvas.height = window.innerHeight;
  let seed = 31;
  function random() {
    seed = Math.imul(seed, 16807) >>> 0;
    return seed / 4294967296;
  }
  function gradient(gradient, stops) {
    stops.forEach(([p, color]) => gradient.addColorStop(p, color));
    return gradient;
  }
  function glow(x, y, r, color) {
    ctx.fillStyle = gradient(ctx.createRadialGradient(x,y,0,x,y,r), [[0,color],[1,'transparent']]);
    ctx.fillRect(x-r,y-r,2*r,2*r);
  }
  function polygon(color, points) {
    ctx.beginPath();
    for (const [x,y] of points) ctx.lineTo(x,y);
    ctx.closePath();
    ctx.fillStyle = color;
    ctx.fill();
  }
  ctx.fillStyle = gradient(ctx.createLinearGradient(0,0,0,h),
    [[0,'#020b17'],[0.45,'#103653'],[0.77,'#275972'],[1,'#071726']]);
  ctx.fillRect(0,0,w,h);
  ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 110; i++) {
    const x = random()*w, y = h*(.56 - .32*x/w + (random()-.5)*.24);
    glow(x,y,h*(.02 + random()*.18),i%3 ? '#4e92ce12' : '#f2aca01b');
  }
  for (let i = 0; i < w*h/400; i++) {
    const x = (w + random()*w - heading*3) % w, y = random()*h;
    const s = .35 + random()**5*1.3;
    ctx.fillStyle = palette[i%3];
    ctx.fillRect(x,y,s,s);
    if (s > 1.58) glow(x,y,4,'#87cfffaa');
  }
  const r = 2.2*Math.max(h,w);
  ctx.save();
  ctx.translate(w*.5, h*.64);
  ctx.rotate(-.18);
  ctx.translate(0,r);
  const surface = gradient(ctx.createRadialGradient(0,0,r-h*.45,0,0,r+h*.05),
    [[0,'#030d1c'],[.4,'#082039'],[.74,'#236480'],[.87,'#6ca7b1'],[.895,'#ffe4a9'],
      [.9,'#fff9ef'],[.91,'#ffcca3dd'],[.93,'#79c6f170'],[1,'#5287b600']]);
  ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = surface;
  ctx.fillRect(-w,-r-h*.15,2*w,h);
  ctx.beginPath();
  ctx.arc(0,0,r-2,0,tau);
  ctx.clip();
  for (let i = 0; i < w; i++) {
    const x = (random()-.5)*w*1.4;
    const y = -r + h*random()*.41;
    ctx.fillStyle = i%4 ? '#bae3ee17' : '#071e4023';
    ctx.beginPath();
    ctx.ellipse(x,y,random()*w*.061,random()*h*.008,x/r,0,tau);
    ctx.fill();
  }
  ctx.restore();
  ctx.globalCompositeOperation = 'lighter';
  glow(w*.77,h*.595,Math.min(w,h)*.29,'#ff7327cb');
  glow(w*.77,h*.595,Math.min(w,h)*.09,'#ffc27b');
  ctx.globalCompositeOperation = 'source-over';
  ctx.save();
  ctx.translate(w*.5, h*.69);
  const zoom = Math.min(w/560, h/430, 2);
  ctx.scale(zoom, zoom);
  ctx.rotate(heading*.006);
  for (const sign of [-1, 1]) {
    ctx.save();
    ctx.scale(sign,1);
    polygon('#182537', [[0,-55],[14,-16],[67,28],[70,21],[76,38],[47,31],[14,30],[0,36]]);
    polygon('#90a3af', [[0,-55],[15,-9],[67,28],[43,21],[8,5]]);
    polygon('#344e60', [[8,5],[46,21],[70,33],[25,22],[13,26]]);
    polygon('#ff9766', [[30,6],[37,9],[61,26],[54,24]]);
    polygon('#435664', [[0,-49],[10,-5],[8,27],[0,34]]);
    polygon('#c6e1e3', [[11,11],[23,-17],[20,21],[15,27]]);
    polygon('#273546', [[15,18],[23,-17],[25,23],[19,30]]);
    polygon('#0f1a28', [[0,-35],[6,-14],[5,0],[0,-6]]);
    polygon('#092035', [[8,22],[28,23],[24,34],[10,34]]);
    polygon('#55ddff', [[10,25],[26,26],[23,31],[12,31]]);
    ctx.globalCompositeOperation = 'lighter';
    glow(18,30,22,'#238ee2ff');
    glow(18,30,8,'#befbff');
    if (shots && !hit) {
      polygon('#fff59c', [[47,17],[49,16],[8,-88]]);
    }
    ctx.restore();
  }
  ctx.restore();
  if (hit) glow(0,h*.6,w*.3,'#ff573080');
  ctx.save();
  ctx.translate(w/2,h*.42);
  ctx.strokeStyle = document.documentElement.classList.contains('contrast') ? '#fff790' : '#9bffe6';
  ctx.lineWidth = 1.6;
  for (let i=0; i<4; i++) {
    ctx.rotate(Math.PI*.5);
    ctx.beginPath();
    ctx.moveTo(0,-33);
    ctx.lineTo(0,-21);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(0,0,25,.16,1.4);
    ctx.stroke();
  }
  ctx.fillStyle = '#ffda93';
  ctx.fillRect(-2,-2,4,4);
  ctx.restore();
}

function render() {
  document.querySelector('[aria-label="Hull"]').textContent = (fault === 'stale' ? 100 : hull) + '%';
  el('bar').style.width = hull + '%';
  document.querySelector('[aria-label="Pulses"]').textContent = String(12 - shots);
  el('cells').style.width = (100 * (12 - shots) / 12) + '%';
  flightScene();
}
function fire() { if (shots < 12 && hull) { shots++; hit = false; render(); } }
function damage() { hull = Math.max(0,hull-10); hit = true; render(); }
function settings(show) {
  el('primary').hidden = show;
  el('prefs').hidden = !show;
  el('title').textContent = show ? 'Settings' : 'Flight menu';
  (show ? el('contrast') : el('settings')).focus();
}
function openMenu() {
  settings(false);
  dialog.showModal();
  el('resume').focus();
}
function closeMenu() {
  dialog.close();
  el(fault === 'focus' ? 'menu' : 'fire').focus();
}
function back() { if (el('prefs').hidden) closeMenu(); else settings(false); }
function applyPrefs(save) {
  const contrast = el('contrast').checked, scale = Number(el('scale').value);
  document.documentElement.classList.toggle('contrast',contrast);
  document.documentElement.style.setProperty('--scale',scale/100);
  if (save && fault !== 'persistence') {
    try { localStorage.setItem(prefsKey,JSON.stringify({contrast,scale})); }
    catch { document.querySelector('.hint').textContent = 'Session only. Storage unavailable.'; }
  }
  render();
}

el('fire').onclick = fire;
el('damage').onclick = damage;
el('menu').onclick = openMenu;
el('settings').onclick = () => settings(true);
el('back').onclick = back;
el('resume').onclick = closeMenu;
el('restart').onclick = () => {
  hull = 100; shots = 0; heading = 0; hit = false;
  render();
  closeMenu();
};
for (const key of ['contrast','scale']) el(key).oninput = () => applyPrefs(true);
try {
  const stored = JSON.parse(localStorage.getItem(prefsKey) || '{}');
  el('contrast').checked = stored.contrast === true;
  if ([90,100,110,120].includes(stored.scale)) el('scale').value = stored.scale;
} catch { document.querySelector('.hint').textContent = 'Session only. Storage unavailable.'; }
if (fault === 'overlap') el('restart').style.transform = 'translateY(-22px)';
if (fault === 'name') el('restart').innerHTML = '<span aria-hidden="true">Restart exercise</span>';
applyPrefs(false);
window.addEventListener('resize',flightScene);

function moveFocus(delta,wrap) {
  const items = Array.from(dialog.querySelectorAll('section:not([hidden]) button, section:not([hidden]) input'));
  const position = items.indexOf(document.activeElement) + delta;
  const target = wrap ? (position + items.length) % items.length : Math.max(0,Math.min(position,items.length-1));
  items[target].focus();
}
// Standard controller actions are shared by real hardware polling and the deterministic test shim.
function command(action) {
  if (!dialog.open) {
    if (action === 'menu') openMenu();
    if (action === 'confirm') fire();
    if (action === 'left' || action === 'right') {
      heading = Math.max(-30,Math.min(30,heading + (action === 'left' ? -5 : 5)));
      render();
    }
    return;
  }
  if (action === 'back' || action === 'menu') back();
  else if (action === 'confirm') document.activeElement.click();
  else if (action === 'up' || action === 'down') moveFocus(action === 'up' ? -1 : 1,false);
  else if (document.activeElement === el('scale')) {
    if (action === 'right') el('scale').stepUp();
    if (action === 'left') el('scale').stepDown();
    applyPrefs(true);
  }
}
dialog.oncancel = e => { e.preventDefault(); back(); };
window.addEventListener('keydown',e => {
  if (e.altKey || e.ctrlKey || e.metaKey) return;
  if (e.code === 'Escape') {
    e.preventDefault();
    if (!e.repeat) command('menu');
    return;
  }
  if (dialog.open) {
    if (e.code === 'Space' && fault === 'leak') fire();
    if (e.code === 'Tab') { e.preventDefault(); moveFocus(e.shiftKey ? -1 : 1,true); }
    if (e.code === 'ArrowUp' || e.code === 'ArrowDown') {
      e.preventDefault();
      command(e.code === 'ArrowUp' ? 'up' : 'down');
    }
    return;
  }
  if (e.code === 'Space' && document.activeElement !== el('menu') && document.activeElement !== el('damage')) {
    e.preventDefault();
    if (!e.repeat) fire();
  }
  if (!e.repeat && e.code === 'KeyH') damage();
  if (e.code === 'KeyA' || e.code === 'KeyD') command(e.code === 'KeyA' ? 'left' : 'right');
});
let previous = [];
function poll() {
  const pad = Array.from(navigator.getGamepads()).find(p => p && p.mapping === 'standard');
  if (!pad) { previous = []; return; }
  const current = pad.buttons.map(b => b.pressed);
  for (const [i,action] of Object.entries({0:'confirm',1:'back',9:'menu',12:'up',13:'down',14:'left',15:'right'})) {
    if (current[i] && !previous[i]) command(action);
  }
  previous = current;
  requestAnimationFrame(poll);
}
if (location.hostname === 'pilot.invalid') {
  window.pilot = {command, read: () => ({shots,hull,scale:Number(el('scale').value),contrast:el('contrast').checked})};
} else if (navigator.getGamepads) {
  window.addEventListener('gamepadconnected',() => { if (!previous.length) poll(); });
}
