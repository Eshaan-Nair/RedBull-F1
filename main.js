// One scroll, one step. Movement between steps is a short ready-made film drawn on a canvas;
// at rest a sharper still picture sits on top.
const STEPS = [
  { name: 'Whole car', title: '', text: '', alt: 'Red Bull Formula 1 car, side view' },
  { name: 'Bodywork', title: 'Lift the bodywork', text: 'Two side panels and one engine cover. Everything that makes it fast is packed underneath.', alt: 'The bodywork lifted above the car' },
  { name: 'Engine', title: 'Six small cylinders', text: 'A 1.6 litre turbo V6 with electric power added. The rules allow it to spin at up to 15,000 rpm.', alt: 'Close view of the engine, turbo, battery and radiator' },
  { name: 'Wheels', title: 'One nut each', text: 'A single nut holds each wheel on, so a pit crew can change all four in about two seconds.', alt: 'The four wheels pulled away from the car' },
  { name: 'Every part', title: 'Every last part', text: 'Wings, floor, halo, seat, engine and gearbox, all floating apart.', alt: 'The whole car taken apart' },
];
const $ = (s) => document.querySelector(s);
const stage = $('#stage'), canvas = $('#car'), still = $('#still'), copy = $('#copy'), nav = $('nav');
// Movement follows the computer's own setting until the visitor chooses with the Motion button
const saved = (() => { try { return localStorage.getItem('motion'); } catch { return null; } })();
let moving = saved ? saved === 'on' : !matchMedia('(prefers-reduced-motion: reduce)').matches;
function motion(on, keep) {
  moving = on; document.documentElement.classList.toggle('calm', !on);
  $('#motion').textContent = on ? 'Motion on' : 'Turn motion on'; $('#motion').setAttribute('aria-pressed', on);
  if (keep) { try { localStorage.setItem('motion', on ? 'on' : 'off'); } catch {} }
}
$('#motion').onclick = () => { motion(!moving, true); if (moving) prepare(step); };
const last = STEPS.length - 1;
let step = 0, busy = false, wanted = null;

// ---------- picture size: as wide as the window. The lowest 7% is only floor, so wide windows may cut it off
function size() {
  const w = innerWidth, h = innerHeight, W = Math.min(w, h * 1.91), H = (W * 9) / 16;
  stage.style.setProperty('--w', W + 'px'); stage.style.setProperty('--h', H + 'px');
  stage.style.setProperty('--top', Math.max(0, (h - H) / 2) + 'px');
  stage.style.setProperty('--fill', Math.min(1.35, (w / W) * 1.07));   // the engine close-up grows to reach both sides
  stage.classList.toggle('wide', W < w - 1); stage.classList.toggle('tall', H < h - 1);
}
addEventListener('resize', size); size();

// ---------- the giant word, fitted by measuring the real font
document.fonts.load('400 400px Anton').finally(() => {
  const t = $('#word text'), L = t.getComputedTextLength(), w = 1560;
  t.setAttribute('transform', `translate(${(1920 - w) / 2} 700) scale(${w / L} ${528 / (400 * 0.8604)})`);
});

// ---------- drawing: colour in the top half of the film, see-through mask in the bottom half
const gl = canvas.getContext('webgl', { premultipliedAlpha: true, alpha: true, antialias: false, depth: false, powerPreference: 'high-performance' });
const canFilm = !!gl && location.protocol !== 'file:';
if (canFilm) {
  const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
  const p = gl.createProgram();
  gl.attachShader(p, sh(gl.VERTEX_SHADER, 'attribute vec2 a;varying vec2 v;void main(){v=a*.5+.5;gl_Position=vec4(a,0.,1.);}'));
  gl.attachShader(p, sh(gl.FRAGMENT_SHADER, `precision highp float;varying vec2 v;uniform sampler2D t;uniform vec2 fade;
    void main(){float y=1.-v.y;float px=.75/2160.;vec3 c=texture2D(t,vec2(v.x,min(y*.5,.5-px))).rgb;float m=texture2D(t,vec2(v.x,max(.5+y*.5,.5+px))).r;
    m=clamp((m-.004)/.992,0.,1.);float f=1.;if(fade.x>0.)f*=clamp(min(v.x,1.-v.x)/.03,0.,1.);if(fade.y>0.)f*=clamp(y/.09,0.,1.)*clamp((1.-y)/.12,0.,1.);gl_FragColor=vec4(min(c,vec3(m)),m)*f;}`));
  gl.linkProgram(p); gl.useProgram(p);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p); gl.useProgram(p); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  gl.fadeAt = gl.getUniformLocation(p, 'fade');
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  for (const [k, x] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, x);
}
function draw(video) {
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, video);
  gl.uniform2f(gl.fadeAt, stage.classList.contains('wide') ? 1 : 0, stage.classList.contains('tall') ? 1 : 0);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
}

// ---------- films and stills, fetched before they are needed
const settle = (p, ms = 600) => Promise.race([p.catch(() => {}), new Promise((r) => setTimeout(r, ms))]);   // never wait long
const films = new Map(), stills = new Map();
function film(a, b) {
  const k = `${a}${b}`;
  if (!films.has(k)) {
    const v = document.createElement('video');
    v.muted = true; v.playsInline = true; v.preload = 'auto'; v.src = `media/move${k}.mp4`; v.load();
    films.set(k, v);
  }
  return films.get(k);
}
function picture(i) {
  if (!stills.has(i)) { const im = new Image(); im.src = `media/step${i}.webp`; stills.set(i, settle(im.decode()).then(() => im.src)); }
  return stills.get(i);
}
function prepare(i) {
  if (i < last) { picture(i + 1); if (canFilm && moving) film(i, i + 1); }
  if (i > 0) { picture(i - 1); if (canFilm && moving) film(i, i - 1); }
}
function ready(v, ms = 4000) {
  if (v.readyState >= 3) return Promise.resolve(true);
  return new Promise((ok) => { const t = setTimeout(() => ok(false), ms); v.addEventListener('canplay', () => { clearTimeout(t); ok(true); }, { once: true }); v.addEventListener('error', () => { clearTimeout(t); ok(false); }, { once: true }); });
}
// only one of the two is ever visible, so soft shadows are never drawn twice
function show(what) { still.classList.toggle('on', what === 'still'); canvas.classList.toggle('on', what === 'film'); }
function play(v) {
  return new Promise((done) => {
    let over = false, first = true, guard;
    const end = () => { if (over) return; over = true; clearTimeout(guard); done(!first); };
    const tick = () => {
      if (over) return;
      if (v.readyState >= 2) { draw(v); if (first) { first = false; show('film'); } }
      if (v.ended) return end();
      v.requestVideoFrameCallback ? v.requestVideoFrameCallback(tick) : requestAnimationFrame(tick);
    };
    v.addEventListener('ended', () => { if (!over) { draw(v); end(); } }, { once: true });
    guard = setTimeout(end, 5000);
    v.currentTime = 0;
    v.requestVideoFrameCallback ? v.requestVideoFrameCallback(tick) : requestAnimationFrame(tick);
    v.play().catch(end);
  });
}

// ---------- moving between steps
function words(i) {
  copy.classList.add('out');
  setTimeout(() => {
    copy.innerHTML = STEPS[i].title ? `<h1>${STEPS[i].title}</h1><p>${STEPS[i].text}</p>` : '';
    copy.offsetWidth; copy.classList.remove('out');
  }, 350);
}
function mark(i) {
  stage.dataset.step = i; canvas.setAttribute('aria-label', STEPS[i].alt);
  [...nav.children].forEach((b, n) => (n === i ? b.setAttribute('aria-current', 'step') : b.removeAttribute('aria-current')));
}
async function hop(to) {
  const from = step; step = to; mark(to); words(to);
  const src = picture(to);
  if (canFilm && moving && Math.abs(to - from) === 1) {
    const v = film(from, to);
    if (await ready(v)) await play(v);
  }
  still.src = await src; await settle(still.decode());
  show('still');
  prepare(to);
}
async function go(to) {
  to = Math.max(0, Math.min(last, to));
  if (busy) { wanted = to; return; }
  if (to === step) return;
  busy = true;
  while (step !== to) { await hop(!moving ? to : step + Math.sign(to - step)); if (wanted !== null) { to = wanted; wanted = null; } }
  busy = false; history.replaceState(null, '', '#' + step);
}

// ---------- input: one push of the wheel or trackpad is one step, its leftover glide is ignored
let quietUntil = 0, lastWheel = 0, lastSize = 0;
addEventListener('wheel', (e) => {
  if (e.ctrlKey) return;            // pinch zoom stays the browser's
  e.preventDefault();
  const now = performance.now(), d = Math.abs(e.deltaY), fresh = now - lastWheel > 140 || (d > lastSize * 1.8 && d > 30);
  lastWheel = now; lastSize = d;
  if (busy || now < quietUntil || !fresh || d < 4) return;
  quietUntil = now + 500; go(step + Math.sign(e.deltaY));
}, { passive: false });
let y0 = null;
stage.addEventListener('pointerdown', (e) => { if (e.pointerType !== 'mouse') y0 = e.clientY; });
addEventListener('pointerup', (e) => { if (y0 === null) return; const d = y0 - e.clientY; y0 = null; if (Math.abs(d) > 36 && !busy) go(step + Math.sign(d)); });
addEventListener('pointercancel', () => { y0 = null; });
addEventListener('keydown', (e) => {
  if (e.altKey || e.ctrlKey || e.metaKey) return;
  const k = e.key, onButton = e.target.closest('button,a');
  if (k === 'ArrowDown' || k === 'PageDown' || (k === ' ' && !onButton && !e.shiftKey)) go(step + 1);
  else if (k === 'ArrowUp' || k === 'PageUp' || (k === ' ' && !onButton)) go(step - 1);
  else if (k === 'Home') go(0); else if (k === 'End') go(last); else return;
  e.preventDefault();
});
STEPS.forEach((s, i) => { const b = document.createElement('button'); b.textContent = s.name; b.setAttribute('aria-label', s.name); b.onclick = () => go(i); nav.append(b); });
$('.logo').onclick = (e) => { e.preventDefault(); go(0); };

// ---------- start (a link such as #3 opens on that step)
const start = Math.max(0, Math.min(last, parseInt(location.hash.slice(1)) || 0));
motion(moving); step = start; mark(start); words(start);
if (start) still.src = `media/step${start}.webp`;
picture(start).then(() => prepare(start));
