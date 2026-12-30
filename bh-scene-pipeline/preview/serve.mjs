// Local pilot only. No static root, filesystem paths or write APIs exposed.
import http from 'node:http';
import { randomBytes } from 'node:crypto';
import { lstat, readFile } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { once } from 'node:events';

const appFiles = new Map([
  ['/', 'index.html'], ['/viewer.js', 'viewer.js'], ['/style.css', 'style.css'],
  ...['build/three.module.js', 'build/three.core.js', 'examples/jsm/loaders/GLTFLoader.js',
    'examples/jsm/utils/SkeletonUtils.js', 'examples/jsm/utils/BufferGeometryUtils.js']
    .map(file => ['/three/' + file, 'node_modules/three/' + file]),
]);
const media = {html:'text/html', css:'text/css', js:'text/javascript', json:'application/json', glb:'model/gltf-binary'};

export async function serve(bundle, pin = '') {
  if (!bundle || (pin && !/^[a-f0-9]{64}$/.test(pin))) {
    throw Error('Expected a pilot BUNDLE directory and optional inventory SHA-256 (lowercase hex)');
  }

  // Freeze the four inputs as one snapshot. A changed file requires a server restart.
  const files = new Map();
  const nonce = randomBytes(18).toString('base64');
  const root = resolve(bundle);
  for (const dir of [root, join(root, 'assets')]) {
    if (!(await lstat(dir)).isDirectory()) throw Error('Expected a physical directory');
  }
  for (const name of ['inventory.json', 'scene.json', 'assets/module.glb', 'assets/beacon.glb']) {
    const path = join(root, name);
    if (!(await lstat(path)).isFile()) throw Error('Expected a regular file for ' + name);
    files.set('/bundle/' + name, await readFile(path));
  }
  for (const [route, name] of appFiles) {
    const data = await readFile(new URL(name, import.meta.url));
    files.set(route, route === '/' ?
      data.toString().replace('INVENTORY_PIN', pin).replace('IMPORT_NONCE', nonce) : data);
  }

  const server = http.createServer((req, res) => {
    if (req.headers.host !== authority || req.method !== 'GET' || !files.has(req.url)
      || req.headers['sec-fetch-site'] === 'cross-site') {
      res.writeHead(404).end();
      return;
    }
    const suffix = req.url === '/' ? 'html' : req.url.split('.').at(-1);
    res.writeHead(200, {
      'Content-Type': media[suffix],
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
      'Cross-Origin-Resource-Policy': 'same-origin',
      'Content-Security-Policy': `default-src 'none'; script-src 'self' 'nonce-${nonce}'; connect-src 'self' blob:; style-src 'self'; img-src blob: data:; frame-ancestors 'none'`,
    });
    res.end(files.get(req.url));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const authority = '127.0.0.1:' + server.address().port;
  return {url: 'http://' + authority, close: () => server.close()};
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const { url } = await serve(...process.argv.slice(2));
  console.log('BH Scene Pipeline • local preview at ' + url + ' • Ctrl+C to stop');
}
