// A synthetic flight deck. All pilot commands come through the browser's input APIs.
(mode => {
  if (THREE.REVISION !== '160') throw Error('Expected Three.js r160');
  const renderer = new THREE.WebGLRenderer({antialias: false, preserveDrawingBuffer: true});
  renderer.setSize(256, 256);
  const canvas = renderer.domElement;
  canvas.tabIndex = 0;
  canvas.style.outline = 'none';
  document.body.style.cssText = 'margin:0;overflow:hidden';
  document.body.append(canvas);

  const scene = new THREE.Scene(), ship = new THREE.Group();
  const camera = new THREE.OrthographicCamera(-128, 128, 128, -128, 1, 400);
  camera.position.z = 200;
  scene.background = new THREE.Color(0x0b1d31);
  scene.add(ship);
  function panel(x, y, w, h, color) {
    const part = new THREE.Mesh(new THREE.BoxGeometry(w, h, 4), new THREE.MeshBasicMaterial({color}));
    part.position.set(x, y, 0);
    ship.add(part);
  }
  panel(0, 0, 16, 80, 0xceebff);
  panel(0, -12, 108, 12, 0x37b0c2);
  panel(-40, -22, 12, 8, 0xe4b766);
  panel(0, 64, 12, 8, 0xff407c);
  renderer.render(scene, camera);
  let thrust = false;
  const events = [];
  const locked = () => document.pointerLockElement === canvas;
  const record = (event, name) => events.push({name, trusted: event.isTrusted, thrust});
  canvas.addEventListener('click', () => canvas.requestPointerLock());
  document.addEventListener('pointerlockchange', e => {
    if (!locked()) thrust = false;
    record(e, locked() ? 'lock' : 'unlock');
  });
  document.addEventListener('pointerlockerror', e => record(e, 'lock-error'));
  window.addEventListener('blur', e => {
    if (mode !== 'stuck') thrust = false;
    record(e, 'blur');
  });
  window.addEventListener('keyup', e => {
    if (e.code === 'KeyW') thrust = false;
    record(e, 'up-' + e.code);
  });
  window.addEventListener('keydown', e => {
    if (e.repeat) return;
    if (e.code === 'KeyW') thrust = true;
    if (locked() && e.code === 'KeyX') document.exitPointerLock();
    if (locked() && (e.code === 'KeyQ' || e.code === 'KeyE')) {
      const angle = e.code === 'KeyQ' ? Math.PI / 2 : -Math.PI / 2;
      ship.rotateZ(mode === 'reversed' ? -angle : angle);
      if (mode !== 'frozen') renderer.render(scene, camera);
    }
    record(e, 'down-' + e.code);
  });

  const gl = renderer.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info');
  const axis = (x,y,z) => new THREE.Vector3(x,y,z).applyQuaternion(ship.quaternion).toArray();
  window.readFlight = () => {
    if (gl.isContextLost()) throw Error('WebGL context lost');
    return {events, thrust, focused: document.hasFocus(), locked: locked(),
            gpu: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'unknown',
            q: ship.quaternion.toArray(), forward: axis(0,0,-1), up: axis(0,1,0), right: axis(1,0,0)};
  };
})(window.name);
