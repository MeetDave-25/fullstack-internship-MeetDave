// The pop-up book. Scroll position turns the pages; the paper folds with real V-fold geometry.
import {
  WebGLRenderer, Scene, PerspectiveCamera, HemisphereLight, DirectionalLight, PMREMGenerator, NoToneMapping, PCFSoftShadowMap,
  SRGBColorSpace, MeshStandardMaterial, ShadowMaterial, DoubleSide, FrontSide, BackSide, Group, Mesh, PlaneGeometry, TextureLoader, Vector3, Matrix4,
} from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import bookGLB from './book.glb';
import knightGLB from './knight.glb';
import plan from './spreads.json';
import face from '../assets/meet-dave.webp';

const root = document.documentElement;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const mix = (a, b, t) => a + (b - a) * t;
const smooth = (t) => t * t * (3 - 2 * t);
const PW = 1.7, PD = 2.1, SPREADS = 10;
const PAGES = ['#fff1d6', '#e6b06c', '#86c871', '#cfdcff', '#93cd77', '#ecc9b4', '#a5dcae', '#b9c4ee', '#a9d264', '#b4dc8a', '#3f8a63', '#fff1d6'];

async function start() {
  const canvas = document.createElement('canvas');
  canvas.className = 'book3d';
  canvas.setAttribute('aria-hidden', 'true');
  const renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'high-performance' });
  renderer.toneMapping = NoToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFSoftShadowMap;
  const scene = new Scene();
  const camera = new PerspectiveCamera(26, 1, 0.5, 60);
  scene.environment = new PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture;
  scene.environmentIntensity = 0.28;
  scene.add(new HemisphereLight('#ffffff', '#f3d9c4', 1.0));
  const sun = new DirectionalLight('#fff4e2', 1.75);
  sun.position.set(-3.2, 5.2, 4.2); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 5; sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.012;
  Object.assign(sun.shadow.camera, { left: -3.4, right: 3.4, top: 3.4, bottom: -3.4, near: 1, far: 16 });
  scene.add(sun);

  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const [glb, kn, photo] = await Promise.all([loader.parseAsync(bookGLB.buffer, ''), loader.parseAsync(knightGLB.buffer, ''), new TextureLoader().loadAsync(face)]);
  photo.colorSpace = SRGBColorSpace; photo.anisotropy = 8;
  const part = (n) => glb.scene.getObjectByName(n);

  const grain = (m) => {                                   // faint paper fibres
    m.onBeforeCompile = (s) => {
      s.vertexShader = 'varying vec3 vGrain;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vGrain = (modelMatrix * vec4(position, 1.0)).xyz;');
      s.vertexShader = s.vertexShader.replace('(modelMatrix * vec4(position, 1.0)).xyz', 'position');
      s.fragmentShader = `varying vec3 vGrain;
        float h31(vec3 p){ p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
      ` + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
        diffuseColor.rgb *= .955 + .06 * h31(floor(vGrain * GRAIN)) + .025 * h31(floor(vGrain * vec3(GRAIN * .2, GRAIN * .5, GRAIN * .2)));`.replaceAll('GRAIN', m.userData.grain));
    };
    return m;
  };
  const paperMat = new MeshStandardMaterial({ vertexColors: true, roughness: 0.92, side: DoubleSide, userData: { grain: '260.0' } });
  grain(paperMat);

  const world = new Group(), book = new Group();
  scene.add(world); world.add(book);
  const hold = (o) => { const pivot = new Group(); pivot.matrixAutoUpdate = false; pivot.add(o); book.add(pivot); return pivot; };
  const shade = (o, m) => { o.traverse((c) => { if (c.isMesh) { c.castShadow = c.receiveShadow = true; if (m) c.material = m; c.frustumCulled = false; } }); return o; };

  /* ---------- paper ---------- */
  const layers = plan.layers.map(([k, z, phi, g], i) => ({ k, z, g, s: Math.sin((phi * Math.PI) / 180), c: Math.cos((phi * Math.PI) / 180), left: hold(shade(part('L' + i), paperMat)), right: hold(shade(part('R' + i), paperMat)) }));
  const riders = plan.riders.map(([k, x, y, z], i) => ({ k, x, y, z, sway: 1, i, node: hold(shade(part('P' + i), paperMat)) }));

  // the paper portrait stands behind the desk; the knight stands on it
  const me = new Mesh(new PlaneGeometry(1.03, 1), new MeshStandardMaterial({ map: photo, alphaTest: 0.5, side: DoubleSide, roughness: 0.9, envMapIntensity: 0.4 }));
  me.castShadow = true; me.frustumCulled = false; me.position.y = 0.5; const doll = new Group(); doll.add(me); doll.scale.setScalar(1.02);
  riders.push({ k: 1, x: 0, y: 0.36, z: -0.14, sway: 0, i: 0, node: hold(doll) });
  const knight = kn.scene; shade(knight); knight.scale.setScalar(0.3); knight.rotation.y = -0.4;
  riders.push({ k: 1, x: 0.78, y: 0.47, z: 0.1, sway: 0, i: 0, node: hold(knight) });

  /* ---------- covers, page blocks and turning leaves ---------- */
  const front = new Group(), back = new Group();
  front.add(shade(part('FrontHalf'))); back.add(shade(part('BackHalf')), shade(part('Ribbon')));
  for (const half of [front, back]) half.traverse((o) => { if (o.material?.name === 'gold') { o.material.metalness = 0.55; o.material.roughness = 0.3; o.material.color.set('#ffc94d'); o.material.emissive.set('#8a5a08'); o.material.envMapIntensity = 2.5; } });
  const pageGeo = new PlaneGeometry(PW - 0.02, PD - 0.02, 1, 1).rotateX(-Math.PI / 2).translate(PW / 2 - 0.014, 0, 0);
  const sheet = () => { const m = new Mesh(pageGeo, grain(new MeshStandardMaterial({ roughness: 0.95, side: DoubleSide, userData: { grain: '180.0' } }))); m.receiveShadow = true; return m; };
  const leftPage = sheet(), rightPage = sheet();
  leftPage.position.y = -0.001; rightPage.position.y = 0.001;
  front.add(leftPage); back.add(rightPage); book.add(front, back);

  const SEG = 28;
  const leafMesh = (side) => { const m = new Mesh(new PlaneGeometry(1, PD - 0.02, SEG, 1), grain(new MeshStandardMaterial({ roughness: 0.95, side, userData: { grain: '180.0' } }))); m.castShadow = side === FrontSide; m.receiveShadow = true; m.frustumCulled = false; book.add(m); return m; };
  const leaves = Array.from({ length: SPREADS - 1 }, () => ({ up: leafMesh(FrontSide), down: leafMesh(BackSide) }));
  const bend = (geo, t, off) => {
    const p = geo.attributes.position; let x = 0, y = 0; const a = t * Math.PI, curl = Math.sin(a) * 0.32, step = (PW - 0.02) / SEG;
    for (let i = 0; i <= SEG; i++) {
      const u = i / SEG, ang = a - curl * u * u; if (i) { x += Math.cos(ang) * step; y += Math.sin(ang) * step; }
      const nx = -Math.sin(ang) * off, ny = Math.cos(ang) * off;
      p.setXYZ(i, x + nx, y + ny, -(PD - 0.02) / 2); p.setXYZ(i + SEG + 1, x + nx, y + ny, (PD - 0.02) / 2);
    }
    p.needsUpdate = true; geo.computeVertexNormals();
  };

  const ground = new Mesh(new PlaneGeometry(30, 30).rotateX(-Math.PI / 2), new ShadowMaterial({ opacity: 0.2 }));
  ground.receiveShadow = true; ground.position.y = -0.24; scene.add(ground);

  /* ---------- the fold ---------- */
  const X = new Vector3(), Y = new Vector3(), Z = new Vector3(), aL = new Vector3(), aR = new Vector3();
  const place = (node, z, flat, x = 0, y = 0) => {
    Z.crossVectors(X, Y); const l = Z.length() || 1; Z.multiplyScalar(flat / l);
    node.matrix.makeBasis(X, Y, Z).setPosition(X.x * x + Y.x * y, X.y * x + Y.y * y, z + X.z * x + Y.z * y); node.matrixWorldNeedsUpdate = true;
  };
  const crease = (l, r, s, c, g) => {                      // the one direction both glued halves can share
    aL.set(Math.cos(l) * s, Math.sin(l) * s, g * c); aR.set(Math.cos(r) * s, Math.sin(r) * s, g * c); 
    const lean = (1 - (l - r) / Math.PI) ** 1.25 * (Math.PI / 2), mid = (l + r) / 2;   // folds back (g = 1) or forward (g = -1) as the page shuts
    Y.set(Math.cos(mid) * Math.cos(lean), Math.sin(mid) * Math.cos(lean), -g * Math.sin(lean));
  };

  /* ---------- scroll to page number ---------- */
  const marks = [...document.querySelectorAll('[data-spread]')].slice(1);
  let W = 0, H = 0, CW = 0, CHh = 0, wide = true, dpr = Math.min(devicePixelRatio || 1, 2), f = 0, first = true;
  const mouse = { x: 0, y: 0, tx: 0, ty: 0 };
  const target = () => marks.reduce((n, el) => { const t = el.getBoundingClientRect().top; return n + smooth(wide ? clamp((H * 0.9 - t) / (H * 0.62)) : clamp((H * 1.0 - t) / (H * 0.55))); }, 0);
  const resize = () => {
    W = root.clientWidth; H = innerHeight; wide = W > 860; CW = W; CHh = wide ? H : Math.round(H * 0.46);
    renderer.setPixelRatio(dpr); renderer.setSize(CW, CHh, true); camera.aspect = CW / CHh;
    if (wide) camera.setViewOffset(CW, CHh, -CW * 0.215, 0, CW, CHh); else camera.clearViewOffset();
    camera.updateProjectionMatrix();
  };
  const look = new Vector3();

  const draw = (now) => {
    const time = now / 1000, goal = target(), dt = Math.min(0.1, (now - (draw.last || now)) / 1000); draw.last = now;
    if (first) { f = goal; first = false; } else f += clamp((goal - f) * (1 - Math.exp(-dt * 9)), -dt * 6, dt * 6);
    if (Math.abs(goal - f) < 0.0005) f = goal;
    mouse.x += (mouse.tx - mouse.x) * 0.06; mouse.y += (mouse.ty - mouse.y) * 0.06;
    const turn = (i) => clamp(f - i), ang = (i) => turn(i) * Math.PI;

    front.rotation.z = ang(0); back.rotation.z = ang(SPREADS);
    const spread = clamp(Math.floor(f + 1e-4), 0, SPREADS), moving = f - spread > 1e-4 ? 1 : 0;   // the leaf that is turning now
    leftPage.material.color.set(PAGES[clamp(spread, 1, SPREADS)]); rightPage.material.color.set(PAGES[clamp(spread + moving, 1, SPREADS)]);
    leaves.forEach((leaf, j) => {
      const i = j + 1, t = turn(i), on = t > 0.0001 && t < 0.9999; leaf.up.visible = leaf.down.visible = on; if (!on) return;
      bend(leaf.up.geometry, t, 0.002); bend(leaf.down.geometry, t, -0.002);
      leaf.up.material.color.set(PAGES[i]); leaf.down.material.color.set(PAGES[i + 1]);
    });

    const show = (k) => { const l = ang(k - 1), r = ang(k), open = l - r; return open > 0.03 ? [l, r, open] : null; };
    for (const y of layers) {
      const o = show(y.k); y.left.visible = y.right.visible = !!o; if (!o) continue;
      const flat = 0.04 + 0.96 * smooth(clamp(o[2] / 1.8)); crease(o[0], o[1], y.s, y.c, y.g);
      X.copy(aR); place(y.right, y.z, flat); X.copy(aL).negate(); place(y.left, y.z, flat);
    }
    for (const q of riders) {
      const o = show(q.k); q.node.visible = !!o; if (!o) continue;
      const flat = 0.04 + 0.96 * smooth(clamp(o[2] / 1.8)); crease(o[0], o[1], 0.995, 0.0998, 1);
      X.subVectors(aR, aL).multiplyScalar(0.5); const live = smooth(clamp((o[2] - 2) / 1.1)) * q.sway;
      place(q.node, q.z, flat, q.x + Math.sin(time * 0.9 + q.i * 2) * 0.03 * live, q.y + Math.sin(time * 1.3 + q.i * 1.7) * 0.045 * live);
    }

    // closed: held up to the reader. Open: lying on the desk.
    const closed = 1 - smooth(clamp(f)), done = smooth(clamp(f - SPREADS)), lift = Math.max(closed, done), wob = Math.sin(time * 0.8);
    book.position.set((-PW / 2) * (1 + Math.cos(front.rotation.z)) / 2 + (PW / 2) * (1 - Math.cos(back.rotation.z)) / 2, 0, 0);
    world.position.set(0, lift * (0.72 + wob * 0.03), 0);
    const drift = Math.sin(f * Math.PI * 2 + 0.6) * 0.1 * (1 - lift);
    world.rotation.set(lift * 0.94 + mouse.y * 0.12 * (0.4 + lift), closed * -0.0 + mouse.x * 0.35 + drift, closed * -0.34 + done * 0.24 + Math.sin(time * 0.6) * 0.035 * lift, 'YXZ');
    ground.material.opacity = 0.2 - lift * 0.08;

    const tan = Math.tan((camera.fov * Math.PI) / 360), needW = wide ? 4.3 / 0.56 : 4.05, needH = wide ? 3.15 : 2.9;
    const d = Math.max(needW / (2 * tan * camera.aspect), needH / (2 * tan)), pitch = mix(0.47, 0.42, lift);
    look.set(0, mix(0.52, 0.62, lift) + (wide ? 0 : 0.2), 0); camera.position.set(0, look.y + Math.sin(pitch) * d, Math.cos(pitch) * d); camera.lookAt(look);
    renderer.render(scene, camera);
  };

  document.body.append(canvas); resize();
  addEventListener('resize', () => { if (root.clientWidth !== W || Math.abs(innerHeight - H) > 120) resize(); });
  addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') { mouse.tx = e.clientX / W - 0.5; mouse.ty = e.clientY / H - 0.5; } }, { passive: true });
  let last = 0, n = 0, slow = 0;
  draw(performance.now());
  root.classList.add('is-3d');
  renderer.setAnimationLoop((now) => {
    if (last && n < 90 && now - last < 500) { n++; if (now - last > 34) slow++; if (n === 90 && slow > 45 && dpr > 1) { dpr = 1; sun.shadow.mapSize.set(1024, 1024); sun.shadow.map?.dispose(); sun.shadow.map = null; resize(); } }
    last = now; draw(now);
  });
}

// Reduced motion, no WebGL or an error: the page keeps its pictures and stays complete.
if (!matchMedia('(prefers-reduced-motion: reduce)').matches) start().catch((e) => { root.classList.remove('is-3d'); document.querySelector('.book3d')?.remove(); console.info('3D book off:', e); });
