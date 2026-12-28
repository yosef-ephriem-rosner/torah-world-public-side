import { Scene, PerspectiveCamera, WebGLRenderer, Mesh, BoxGeometry, MeshLambertMaterial, AmbientLight, DirectionalLight, Color } from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
const s = new Scene(); s.background = new Color('#fffdf8'); const c = new PerspectiveCamera(40, innerWidth / innerHeight, 1, 2000); c.position.set(-60, 190, 480);
const r = new WebGLRenderer({ antialias: true }); r.setSize(innerWidth, innerHeight); document.body.append(r.domElement);
s.add(new AmbientLight('#fff', 1.6)); const l = new DirectionalLight('#fff', 2.2); l.position.set(-200, 300, 400); s.add(l);
const box = (p, d, k) => { const m = new Mesh(new BoxGeometry(d[0], d[2], d[1]), new MeshLambertMaterial({ color: k })); m.position.set(p[0] + d[0] / 2 - 130, p[2] + d[2] / 2, -(p[1] + d[1] / 2)); s.add(m); };
const W = '#d8ccb4', R = '#8d3b36'; [[[0, 0, 0], [82, 26, 190], W], [[178, 0, 0], [82, 26, 190], W], [[82, 0, 150], [96, 26, 40], W], [[74, -4, 0], [112, 34, 8], W], [[68, -2, 78], [8, 2, 26], R], [[184, -2, 78], [8, 2, 26], R], [[116, -2, 158], [28, 2, 8], R]].forEach(a => box(...a));
const o = new OrbitControls(c, r.domElement); o.target.set(0, 95, 0); (function f() { o.update(); r.render(s, c); requestAnimationFrame(f); })(); window.ready = 1;
