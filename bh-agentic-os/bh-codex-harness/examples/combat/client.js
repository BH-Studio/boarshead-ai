// Synthetic target range. Only keyboard events supply actions. No simulation timer or network.
(() => {
  'use strict';
  if (THREE.REVISION !== '160') throw Error('Three.js r160 required');
  const fault = window.name;
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
  renderer.setSize(320, 192);
  const canvas = renderer.domElement;
  canvas.tabIndex = 0;
  canvas.style.outline = 'none';
  document.body.style.cssText = 'margin:0;overflow:hidden;background:#061629';
  document.body.appendChild(canvas);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x061629);
  const camera = new THREE.OrthographicCamera(-160, 160, 96, -96, 1, 400);
  camera.position.z = 200;
  function box(parent, x, y, z, w, h, color) {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, 1), new THREE.MeshBasicMaterial({color}));
    mesh.position.set(x, y, z);
    parent.add(mesh);
    return mesh;
  }
  for (let i = 0; i < 70; ++i) {
    box(scene, (i * 137) % 350 - 160, (i * 47) % 192 - 96, -10, 1, 1, 0x467391);
  }
  const ship = new THREE.Group();
  scene.add(ship);
  box(ship, -68, 0, 0, 10, 32, 0x5389bd);
  box(ship, -70, 0, 2, 28, 8, 0x64e6cd);
  box(ship, -64, 0, 4, 12, 8, 0xff407c);
  const target = box(scene, 64, 0, 2, 20, 20, 0x75bcff);
  const tracer = box(scene, 16, 0, 3, 12, 4, 0xffda45);
  const hud = new THREE.Group();
  scene.add(hud);
  box(hud, 0, 72, 0, 104, 12, 0x20385a);
  const bar = box(hud, 0, 72, 2, 100, 8, 0x5cff88);

  const events = [];
  let right = false, fire = false, hidden = false, attached = true, reattached = false;
  const initial = () => ({tick: 0, x: 0, ammo: 2, active: false, hits: 0, hull: 100});
  let state = initial();
  function draw() {
    ship.position.x = state.x;
    camera.position.x = fault === 'camera' ? 0 : state.x / 2;
    hud.position.x = camera.position.x;
    hud.visible = attached;
    const health = fault === 'stale' && reattached ? 100 : state.hull;
    bar.scale.x = health / 100;
    bar.position.x = (health - 100) / 2;
    target.material.color.setHex(state.hits ? 0xff8c42 : 0x75bcff);
    tracer.visible = state.active && !hidden;
    if (fault !== 'frozen' || !state.tick) renderer.render(scene, camera);
  }
  function advance() {
    ++state.tick;
    if (right) state.x += 16;
    if (state.active) {
      state.active = false;
      if (!(fault === 'lost' && hidden)) {
        ++state.hits;
        state.hull -= 10;
      }
    }
    if (fire && state.ammo) {
      --state.ammo;
      state.active = true;
    }
    fire = false;
    draw();
  }
  function key(e) {
    if (e.repeat) return;
    const down = e.type === 'keydown';
    events.push((e.isTrusted ? '' : '!') + (down ? '+' : '-') + e.code);
    if (e.code === 'KeyD') right = down;
    if (!down) return;
    if (e.code === 'Space') fire = true;
    if (e.code === 'KeyV') hidden = true;
    if (e.code === 'KeyH') {
      attached = !attached;
      reattached = attached;
    }
    if (e.code === 'KeyR') {
      const previous = state.ammo;
      state = initial();
      if (fault === 'restart') state.ammo = previous;
      attached = true;
      right = fire = hidden = reattached = false;
    }
    draw();
  }
  canvas.addEventListener('keydown', key);
  canvas.addEventListener('keyup', key);
  canvas.addEventListener('blur', () => { right = fire = false; });
  draw();
  const gl = renderer.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info');
  window.rangeTest = {
    advance(n) { for (let i = 0; i < n; ++i) advance(); },
    read() {
      if (gl.isContextLost()) throw Error('WebGL context lost');
      return { input: {events: events.join(' '), focused: document.activeElement === canvas, right},
               state: {...state}, camera: {x: camera.position.x} };
    },
    gpu: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'unknown'
  };
})();
