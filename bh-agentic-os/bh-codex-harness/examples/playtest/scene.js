// Fixed-step synthetic lab. CSS pixels in a 400 x 200 viewport, 20 per world unit.
(mode => {
  if (THREE.REVISION !== '160') throw new Error('Unexpected Three.js revision');
  // A tiny import-free WASM simulation. One unit of x is half a world unit.
  // (module
  //   (func (export "step") (param i32 i32) (result i32)
  //     local.get 0 local.get 1 i32.add)
  //   (func (export "fire") (param i32 i32) (result i32)
  //     local.get 0 local.get 1 i32.ge_u))
  const module = new WebAssembly.Module(new Uint8Array([
    0, 97, 115, 109, 1, 0, 0, 0,
    1, 7, 1, 0x60, 2, 0x7f, 0x7f, 1, 0x7f,
    3, 3, 2, 0, 0,
    7, 15, 2, 4, 115, 116, 101, 112, 0, 0, 4, 102, 105, 114, 101, 0, 1,
    10, 17, 2,
    7, 0, 0x20, 0, 0x20, 1, 0x6a, 0x0b,
    7, 0, 0x20, 0, 0x20, 1, 0x4f, 0x0b
  ]));
  const sim = new WebAssembly.Instance(module).exports;
  const renderer = new THREE.WebGLRenderer({preserveDrawingBuffer: true, antialias: false});
  renderer.setSize(400, 200);
  document.body.style.margin = '0';
  document.body.append(renderer.domElement);
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(-10, 10, 5, -5, 0.1, 20);
  camera.position.z = 8;
  scene.background = new THREE.Color(0x102238);
  const ship = new THREE.Mesh(new THREE.BoxGeometry(1.5, 1, 0.5),
    new THREE.MeshBasicMaterial({color: 0x48e8cc}));
  scene.add(ship);
  const gl = renderer.getContext();
  const ext = gl.getExtension('WEBGL_debug_renderer_info');
  let tick = 0, x = -8, right = false, next = 0, ammo = 3, shots = 0, presses = 0;
  const draw = () => {
    ship.position.x = x / 2;
    renderer.render(scene, camera);
  };
  window.onkeydown = e => {
    if (e.code === 'KeyD') right = true;
    if (e.code === 'Space' && !e.repeat) {
      presses++;
      if (ammo > 0 && sim.fire(tick, next)) {
        ammo--;
        shots++;
        next = tick + (mode === 'late' ? 11 : 10);
      }
    }
  };
  window.onkeyup = e => { if (e.code === 'KeyD') right = false; };
  draw();
  window.lab = {
    gpu: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'unknown',
    step(n) {
      for (let i = 0; i < n; i++) {
        tick++;
        x = sim.step(x, Number(right && mode !== 'stuck'));
      }
      if (mode !== 'frozen') draw();
    },
    read() {
      if (gl.isContextLost()) throw new Error('WebGL context lost');
      return {tick, x: x / 2, ammo, shots, presses, right};
    }
  };
})(window.labMode);
