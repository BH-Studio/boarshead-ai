import * as T from 'three';
import { GLTFLoader } from '/three/examples/jsm/loaders/GLTFLoader.js';

const el = (id) => document.getElementById(id);
const vector = (xyz) => new T.Vector3().fromArray(xyz);
const json = bytes => JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(bytes));

async function sha256(bytes) {
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
  return Array.from(hash, x => x.toString(16).padStart(2, '0')).join('');
}

async function fetchBytes(name, expected) {
  const response = await fetch('/bundle/' + name);
  if (!response.ok) throw Error('Missing ' + name);
  const bytes = await response.arrayBuffer();
  const digest = await sha256(bytes);
  if (expected !== '' && expected !== digest) throw Error(name + ' digest mismatch');
  return { bytes, digest };
}

async function load() {
  const pin = document.querySelector('meta[name="inventory-pin"]').content;
  const { bytes, digest } = await fetchBytes('inventory.json', pin);
  const inv = json(bytes);
  const paths = ['assets/beacon.glb', 'assets/module.glb', 'scene.json'];
  if (inv.format !== 'bh.inventory/1' || inv.pipeline !== '0.1.0' ||
      Object.keys(inv.files).length !== paths.length ||
      paths.some(path => !/^[a-f0-9]{64}$/.test(inv.files[path]))) throw Error('Invalid pilot inventory');
  const canonical = JSON.stringify(inv.files, paths) + '\n';
  if (await sha256(new TextEncoder().encode(canonical)) !== inv.revision) throw Error('Invalid scene revision');
  const scene = json((await fetchBytes('scene.json', inv.files['scene.json'])).bytes);
  if (scene.format !== 'bh.scene/1' || scene.id !== 'bay') throw Error('Expected bay in bh.scene/1');

  const manager = new T.LoadingManager();
  manager.setURLModifier(url => {
    if (!url.startsWith('blob:')) throw Error('External GLB resources are disabled');
    return url;
  });
  const loader = new GLTFLoader(manager);
  const models = new Map();
  for (const {id, path} of scene.assets) {
    if (!['module', 'beacon'].includes(id) || path !== 'assets/' + id + '.glb' ||
        models.has(id)) throw Error('Invalid pilot asset ' + id);
    const data = await fetchBytes(path, inv.files[path]);
    models.set(id, (await loader.parseAsync(data.bytes, '')).scene);
  }
  if (models.size !== 2) throw Error('Incomplete pilot assets');
  return { scene, models, inv, digest, pin };
}

function probe(x, colliders) {
  const ray = new T.Ray(new T.Vector3(x, 0, 1), new T.Vector3(0, 0, -1));
  let closest = null;
  for (const {box, owner, id} of colliders) {
    const local = ray.clone().applyMatrix4(owner.matrixWorld.clone().invert());
    const hit = local.intersectBox(box, new T.Vector3());
    if (!hit) continue;
    hit.applyMatrix4(owner.matrixWorld);
    const distance = hit.distanceTo(ray.origin);
    if (distance <= 5 && (!closest || distance < closest.distance)) {
      closest = { id, owner: owner.name, distance, point: hit.toArray() };
    }
  }
  return closest;
}

function row(list, name, value, kind = '') {
  const key = document.createElement('dt');
  const term = document.createElement('dd');
  key.textContent = name;
  key.className = kind;
  term.textContent = value;
  el(list).append(key, term);
}

function label(object, camera, lift, kind) {
  const p = object.position.clone();
  p.y += lift;
  p.project(camera);
  const node = document.createElement('span');
  node.className = kind;
  node.textContent = object.name;
  node.style.left = 50 * (1 + p.x) + '%';
  node.style.bottom = 50 * (1 + p.y) + '%';
  el('labels').append(node);
}

function pose(object, data) {
  object.name = data.id;
  object.position.fromArray(data.position);
  object.quaternion.fromArray(data.rotation);
  if (data.scale) object.scale.fromArray(data.scale);
  return object;
}

async function start() {
  const { scene, models, inv, digest, pin } = await load();
  const renderer = new T.WebGLRenderer({
    canvas: document.querySelector('canvas'), alpha: true, antialias: true, preserveDrawingBuffer: true
  });
  const world = new T.Scene();
  const camera = new T.OrthographicCamera(-8, 8, 6.5, -6.5, .1, 80);
  const target = new T.Vector3(1.25, 0, -4);
  camera.position.copy(target).add(new T.Vector3(-12, 15, -16));
  camera.lookAt(target);
  camera.updateMatrixWorld();

  const sun = new T.DirectionalLight(0xfff9ef, 2.65);
  sun.position.set(-2, 9, -5);
  const grid = new T.GridHelper(40, 40, 0x436174, 0x254154);
  grid.position.y = -1.02;
  world.add(sun, new T.AmbientLight(0xffffff, 1.9), grid);
  const placed = new Map();
  for (const item of scene.placements) {
    const object = pose(new T.Group(), item);
    object.add(models.get(item.asset).clone());
    object.userData.asset = item.asset;
    world.add(object);
    placed.set(item.id, object);
    label(object, camera, item.asset === 'module' ? 2.25 : 1.25, 'placement');
  }
  const overlays = [];
  const colliders = scene.collisions.map(({id, type, center, size, owner}) => {
    if (type !== 'box') throw Error('Unsupported collider ' + id);
    const box = new T.Box3().setFromCenterAndSize(vector(center), vector(size));
    const helper = new T.Box3Helper(box, 0x7effbb);
    helper.material.depthTest = false;
    helper.renderOrder = 1;
    helper.visible = false;
    overlays.push(helper);
    placed.get(owner).add(helper);
    return { id, box, owner: placed.get(owner) };
  });

  for (const marker of scene.markers) {
    const node = pose(new T.Group(), marker);
    const tint = marker.type === 'spawn' ? 0xff369e : 0x66ebd7;
    const dot = new T.Mesh(new T.SphereGeometry(.17, 32, 16), new T.MeshBasicMaterial({ color: tint }));
    const ring = new T.Mesh(new T.RingGeometry(.235, .25, 48), new T.MeshBasicMaterial({ color: tint }));
    ring.quaternion.copy(node.quaternion).invert().multiply(camera.quaternion);
    node.add(dot, ring);
    world.add(node);
    label(node, camera, .65, marker.type);
    row('markers', marker.id, node.position.toArray().join(', '), marker.type);
  }
  const render = () => renderer.render(world, camera);
  render();
  const hit = probe(-3, colliders);
  const miss = probe(0, colliders);

  el('source').textContent = inv.adapter + ' · ' + inv.toolVersion;
  el('digest').textContent = digest;
  row('counts', 'Assets', models.size);
  row('counts', 'Placements', placed.size);
  row('counts', 'Colliders', colliders.length);
  for (const [x, result] of [[-3, hit], [0, miss]]) {
    row('probes', 'x = ' + x + ' m', result ? result.id + ' · z ' + result.point[2].toFixed(2) : 'miss');
  }
  el('boxes').onchange = () => {
    for (const helper of overlays) helper.visible = el('boxes').checked;
    render();
  };
  el('names').onchange = () => {
    for (const node of document.querySelectorAll('.placement')) node.classList.toggle('hidden', !el('names').checked);
  };
  el('status').textContent = pin ? 'Pin and files verified' : 'Files match unpinned inventory';
  return { world, placed, hit, miss, inv, digest, scene, render };
}

export const ready = start();
ready.catch(error => {
  el('status').textContent = error.message;
  el('status').className = 'error';
});
