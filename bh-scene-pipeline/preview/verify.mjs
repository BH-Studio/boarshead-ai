// Browser acceptance oracle. Deliberately independent of the exporter and Three.js projection.
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { serve } from './serve.mjs';

const expected = {
  module_a: [-3, 0, -2], module_b: [3, 0, -2],
  module_c: [-3, 0, -8], module_d: [3, 0, -8],
  beacon_a: [7, 0, -5],
};
const stripes = [[-2.5, 0, -3.01], [3.5, 0, -3.01], [-2.5, 0, -9.01], [1.99, 0, -8.5]];

function project([x, y, z]) {
  // View right = (-.8, 0, .6), up = (.36, .8, .48), 80 px/m. Top-left pixel origin.
  return [
    640 + 80 * (-.8 * (x - 1.25) + .6 * (z + 4)),
    520 - 80 * (.36 * (x - 1.25) + .8 * y + .48 * (z + 4)),
  ];
}

function close(actual, wanted, limit, label) {
  assert.ok(actual.length === wanted.length && Math.hypot(...actual.map((n, i) => n - wanted[i])) <= limit,
    label + ': measured [' + actual + '], expected [' + wanted + '] ± ' + limit);
}

function checkData(data, spawn) {
  assert.equal(data.placements.length, 5);
  assert.equal(data.markerCount, 2);
  assert.equal(data.collisions.length, 4);
  assert.equal(data.sharedGeometry, true);
  assert.equal(data.assetCount, 2);
  close(data.spawn, spawn, .001, 'spawn_a');
  close(data.dock, [0, 1, -6], .001, 'dock_a');
  assert.equal(data.hit?.owner, 'module_a');
  assert.equal(data.hit.id, 'box_a');
  close(data.hit.point, [-3, 0, -1], .001, 'segment hit');
  assert.equal(data.miss, null);
  for (const [id, center] of Object.entries(expected)) {
    const p = data.placements.find(placement => placement.id === id);
    assert.equal(p?.asset, id.split('_')[0], id + ' asset');
    close(p.center, center, .001, id + ' centre');
    close(p.scale, [1, 1, 1], .001, id + ' scale');
    close(p.front, id === 'module_d' ? [-1, 0, 0] : [0, 0, -1], .001, id + ' front');
    if (p.asset !== 'module') continue;
    const collider = data.collisions.find(c => c.owner === id);
    assert.equal(collider?.id, 'box_' + id.at(-1));
    close(collider.center, [0, 0, 0], .001, collider.id + ' centre');
    close(collider.size, [2, 2, 2], .001, collider.id + ' size');
  }
}

function checkImage(frame, spawn) {
  close(frame.marker, project(spawn), 1, 'spawn pixel');
  assert.equal(frame.stripes.length, 4, 'stripe count');
  for (const center of stripes) {
    const target = project(center);
    const nearest = frame.stripes.find(s => Math.hypot(s[0] - target[0], s[1] - target[1]) <= 2);
    assert.ok(nearest, 'stripe missing, mirrored or displaced near ' + target);
  }
}

// Runs in Chromium. Sample the *displayed canvas* without asking the renderer to
// draw another frame. A stale render must stay stale for this measurement.
function readPixels() {
  const canvas = document.querySelector('canvas');
  const { width, height } = canvas;
  const copy = document.createElement('canvas');
  copy.width = width;
  copy.height = height;
  const ctx = copy.getContext('2d');
  ctx.drawImage(canvas, 0, 0);
  const rgba = ctx.getImageData(0, 0, width, height).data;
  const yellow = new Set();
  let x = 0, y = 0, count = 0;
  for (let i = 0; i < width * height; i++) {
    const offset = i * 4;
    const r = rgba[offset], g = rgba[offset + 1], b = rgba[offset + 2];
    if (rgba[offset + 3] < 230) continue;
    if (r > 210 && g < 90 && b > 120) {
      x += i % width + .5;
      y += Math.floor(i / width) + .5;
      count++;
    }
    if (r > 170 && g > 145 && b < 100 && r >= g) yellow.add(i);
  }
  if (count < 400) throw Error('No visible spawn marker');
  const stripes = [];
  // Connected components. Ignore isolated anti-aliasing pixels.
  for (const seed of yellow) {
    yellow.delete(seed);
    const stack = [seed];
    let sx = 0, sy = 0, n = 0;
    while (stack.length) {
      const p = stack.pop();
      sx += p % width + .5;
      sy += Math.floor(p / width) + .5;
      n++;
      for (const q of [p - 1, p + 1, p - width, p + width]) if (yellow.delete(q)) stack.push(q);
    }
    if (n > 1000) stripes.push([sx / n, sy / n]);
  }
  return { marker: [x / count, y / count], stripes };
}

async function measure(browser, bundle, pin, spawn) {
  const start = performance.now();
  const snapshot = await serve(bundle, pin);
  const page = await browser.newPage();
  try {
    await page.goto(snapshot.url);
    const data = await page.evaluate(async () => {
      const { placed, world, scene, hit, miss, inv, digest } = await (await import('/viewer.js')).ready;
      const at = id => world.getObjectByName(id).position.toArray();
      const ctx = document.querySelector('canvas').getContext('webgl2');
      const ext = ctx.getExtension('WEBGL_debug_renderer_info');
      const renderer = ext ? ctx.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'unavailable';
      const geometry = new Set();
      const placements = [...placed].map(([id, obj]) => {
        const asset = obj.userData.asset;
        const meshes = [];
        obj.children[0].traverse(child => { if (child.isMesh) meshes.push(child.geometry.uuid); });
        if (asset === 'module' && meshes.length) geometry.add(meshes.join(','));
        return {
          id, asset, center: obj.position.toArray(), scale: obj.scale.toArray(),
          front: obj.getWorldDirection(obj.position.clone()).negate().toArray(),
        };
      });
      return {
        adapter: inv.adapter, inventory: digest, files: inv.files, renderer,
        placements, sharedGeometry: geometry.size === 1, assetCount: scene.assets.length,
        spawn: at('spawn_a'), dock: at('dock_a'), markerCount: scene.markers.length,
        collisions: scene.collisions, hit, miss,
      };
    });
    const frame = await page.evaluate(readPixels);
    const elapsedMs = Math.round(performance.now() - start);
    checkData(data, spawn);
    checkImage(frame, spawn);

    // Change the rendered geometry only, leaving the declared pose and file bytes intact.
    await page.evaluate(async () => {
      const { placed, render } = await (await import('/viewer.js')).ready;
      placed.get('module_d').children[0].scale.x *= -1;
      render();
    });
    const mirrored = await page.evaluate(readPixels);
    assert.throws(() => checkImage(mirrored, spawn), /stripe/);
    return { ...data, frame, elapsedMs };
  } finally {
    await page.close();
    snapshot.close();
  }
}

// Corrupt responses only in the test page. The local bundles stay unchanged.
async function rejectResponse(browser, bundle, pin, pattern, replacement) {
  const snapshot = await serve(bundle, pin);
  const page = await browser.newPage();
  try {
    if (replacement) {
      await page.route('**/bundle/' + replacement.path, route => route.fulfill({ body: replacement.bytes }));
    }
    await page.goto(snapshot.url);
    await assert.rejects(page.evaluate(async () => (await import('/viewer.js')).ready), pattern);
  } finally {
    await page.close();
    snapshot.close();
  }
}

const [base, edited, basePin, editedPin] = process.argv.slice(2);
if (!base || !edited || Boolean(basePin) !== Boolean(editedPin)) {
  throw Error('Usage: node verify.mjs BASE EDITED [BASE_PIN EDITED_PIN]');
}

const browser = await chromium.launch({
  headless: process.env.BH_HEADED !== '1',
  executablePath: process.env.BH_CHROMIUM || undefined,
  args: process.env.BH_SWIFTSHADER === '1' ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] : [],
});
try {
  const a = await measure(browser, base, basePin, [1, 2, 3]);
  const b = await measure(browser, edited, editedPin, [2, 2, 3]);
  assert.notEqual(a.inventory, b.inventory);
  assert.equal(a.adapter, b.adapter);
  for (const name of ['module', 'beacon']) {
    const path = 'assets/' + name + '.glb';
    assert.equal(a.files[path], b.files[path], path + ' bytes changed');
  }
  assert.deepEqual(a.placements, b.placements);
  assert.deepEqual(a.collisions, b.collisions);
  assert.deepEqual(a.frame.stripes, b.frame.stripes);
  assert.throws(() => checkImage(a.frame, b.spawn), /spawn pixel/);

  await rejectResponse(browser, edited, a.inventory, /inventory\.json digest mismatch/);
  await rejectResponse(browser, edited, '', /scene\.json digest mismatch/, {
    path: 'inventory.json', bytes: await readFile(join(base, 'inventory.json')),
  });
  await rejectResponse(browser, base, a.inventory, /module\.glb digest mismatch/, {
    path: 'assets/module.glb', bytes: Buffer.from('changed after packaging'),
  });
  console.log(JSON.stringify({
    chromium: browser.version(), pinned: Boolean(basePin), base: a, edited: b,
    rejected: ['stale frame', 'mirrored module', 'stale pin', 'stale inventory', 'modified GLB'],
  }, null, 2));
} finally {
  await browser.close();
}
