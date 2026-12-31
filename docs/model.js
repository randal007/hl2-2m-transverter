import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const canvas = document.getElementById('c'), note = document.getElementById('n'), shot = new URLSearchParams(location.search).get('shot');
const gl = new THREE.WebGLRenderer({canvas, antialias: true, alpha: true, preserveDrawingBuffer: !!shot});
gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = .95;
gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(26, 1, 20, 4000);
scene.environment = new THREE.PMREMGenerator(gl).fromScene(new RoomEnvironment(), .03).texture; scene.environmentIntensity = .7;
const sun = new THREE.DirectionalLight(0xffffff, 2.6); sun.position.set(-190, 330, 230); sun.castShadow = true;
sun.shadow.mapSize.set(shot ? 4096 : 2048, shot ? 4096 : 2048); sun.shadow.radius = 5; sun.shadow.bias = -.0004; sun.shadow.normalBias = .25;
Object.assign(sun.shadow.camera, {left: -230, right: 230, top: 230, bottom: -230, near: 50, far: 900}); scene.add(sun);
const fill = new THREE.DirectionalLight(0xdfeaff, .7); fill.position.set(260, 90, 120); scene.add(fill);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.ShadowMaterial({opacity: .28})); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);

// The model's own axes: x right, y up, z towards the front plate. The board's parts face down, so "open" turns the box over.
const flip = new THREE.Group(); scene.add(flip);
const CASE = ['case_bottom', 'rubber_foot'], LID = ['shield_cover'], FAN = ['fan', 'fan_rotor', 'fan_lead'], GUARD = ['guard', 'fan_screw'];
const SHELL = [...CASE, ...LID, ...FAN, ...GUARD, 'heatsink', 'case_top', 'screw', 'front_plate', 'rear_plate', 'so239', 'sma_jack', 'sma_nut', 'small_nut', 'wifi_lead', 'block', 'sensor_block', 'antenna_wire', 'ground_braid'];
const VIEWS = {
  closed: {at: [-.72, .52, 1], dist: 560},
  rear: {at: [.72, .42, -1], dist: 560},
  open: {at: [-.55, .95, 1], dist: 600, over: 1, hide: [...CASE, ...LID, 'front_plate', 'sma_jack', 'sma_nut', 'wifi_lead']},
  apart: {at: [-.95, .34, 1], dist: 1080, over: 1, move: 1},
  board: {at: [-.32, 1.45, -1], dist: 470, over: 1, hide: SHELL},
};
const parts = []; let view, t = 1;
const has = (l, p) => l.includes(p.file);
function shift(p) {                                            // how far each layer moves when it is pulled apart, in the model's axes
  const y = has(GUARD, p) ? 150 : has(FAN, p) ? 105 : p.file === 'heatsink' ? 55 : has(CASE, p) ? -120 : has(LID, p) ? -62 : ['case_top', 'screw', 'block', 'sensor_block'].includes(p.file) ? 0 : -48;
  const end = p.z > 73.5 ? 1 : p.z < -73.5 ? -1 : 0;
  return ['front_plate', 'rear_plate', 'so239', 'sma_jack', 'sma_nut', 'small_nut', 'screw'].includes(p.file) && end ? [0, 0, end * 45] : p.file === 'wifi_lead' ? [0, 0, 45] : [0, y, 0];
}
function size() { const w = innerWidth, h = innerHeight; gl.setPixelRatio(shot ? 1 : Math.min(devicePixelRatio, 2)); gl.setSize(w, h, false); cam.aspect = w / h; if (shot) cam.updateProjectionMatrix(); else cam.setViewOffset(w, h, 0, 48, w, h); draw(); }
let queued = 0;
function draw() { if (!queued) queued = requestAnimationFrame(frame); }
const ctl = new OrbitControls(cam, canvas); ctl.enableDamping = !shot; ctl.dampingFactor = .09; ctl.minDistance = 120; ctl.maxDistance = 1800; ctl.addEventListener('change', draw);
function set(name, now) {
  view = name; const v = VIEWS[name];
  flip.rotation.set(0, 0, v.over ? Math.PI : 0); flip.position.set(0, 0, 0);
  for (const p of parts) { p.o.visible = !(v.hide && has(v.hide, p)) && !(name === 'open' && p.file === 'screw' && p.z > 73.5); p.goal.fromArray(v.move ? shift(p) : [0, 0, 0]).add(p.home); if (now) p.o.position.copy(p.goal); }
  const now2 = parts.map(p => p.o.position.clone()); parts.forEach(p => p.o.position.copy(p.goal)); flip.updateMatrixWorld(true);
  const box = new THREE.Box3(); parts.forEach(p => p.o.visible && box.expandByObject(p.o)); parts.forEach((p, i) => p.o.position.copy(now2[i]));
  floor.position.y = box.min.y - .2; floor.visible = !v.move || !!shot; box.getCenter(ctl.target);
  const wide = Math.min(1, innerWidth / innerHeight / 1.25);
  cam.position.fromArray(v.at).normalize().multiplyScalar(v.dist * (shot ? 1 : 1.12) / wide).add(ctl.target); ctl.update();
  document.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === name));
  t = 0; draw();
}
function frame() {
  queued = 0; let more = ctl.enableDamping && ctl.update();
  if (t < 1) { t += .05; const k = matchMedia('(prefers-reduced-motion:reduce)').matches ? 1 : .16; for (const p of parts) t >= 1 ? p.o.position.copy(p.goal) : p.o.position.lerp(p.goal, k); more = true; }
  gl.render(scene, cam); if (more) draw();
}
const pick = new THREE.Raycaster(), at = new THREE.Vector2(); let down;
canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
canvas.addEventListener('pointerup', e => {
  if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return;
  at.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); pick.setFromCamera(at, cam);
  const hit = pick.intersectObjects(parts.filter(p => p.o.visible).map(p => p.o), true)[0]; note.textContent = '';
  if (hit) { const b = document.createElement('b'); b.textContent = parts.find(p => { let o = hit.object; while (o && o !== p.o) o = o.parent; return o; }).name; note.append(b); } else hint();
});
const hint = () => { note.textContent = 'Drag to turn, pinch or scroll to zoom, tap a part for its name.'; };
document.querySelectorAll('button').forEach(b => b.addEventListener('click', () => set(b.dataset.v)));
addEventListener('resize', size);
new GLTFLoader().load('model.glb', g => {
  const root = g.scene; flip.add(root); root.updateMatrixWorld(true);
  root.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } });
  // Loose nodes straight under the flip group, so that "apart" can move them along the box's own axes.
  const all = []; root.traverse(o => { if (o.userData.file) all.push(o); });
  for (const o of all) { flip.attach(o); const z = new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3()).z; parts.push({o, file: o.userData.file, name: (g.parser.json.nodes[g.parser.associations.get(o)?.nodes] || o).name, home: o.position.clone(), goal: o.position.clone(), z}); }
  size(); const want = shot || location.hash.slice(1); set(VIEWS[want] ? want : 'closed', true); hint();
  if (shot) { document.body.classList.add('shot'); window.studio = {THREE, scene, cam, ctl, gl, sun, fill, floor, parts, set}; document.title = 'ready'; }
}, undefined, () => { note.textContent = "The model couldn't be loaded. Reload the page to try again."; });
