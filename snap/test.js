// node snap/test.js : checks the lens logic against the instrument page's own code
const fs = require('fs'), path = require('path'), assert = require('assert');
const lens = require('./HandChords.js');
const page = fs.readFileSync(path.join(__dirname, '../device/handchords.html'), 'utf8');
const pure = page.slice(page.indexOf('/* ---- PURE-BEGIN'), page.indexOf('/* ---- PURE-END'));
const web = new Function(pure + '; return { buildChord, degreeOf };')();

let n = 0;
for (let key = 0; key < 12; key++) for (const sc of ['major','minor']) for (let oct = -1; oct <= 1; oct++)
  for (let deg = 0; deg < 7; deg++) for (const flip of [false,true]) for (let v = 1; v <= 4; v++) for (const bass of [false,true]){
    const a = web.buildChord(key, sc, oct, deg, flip, v, bass), b = lens.buildChord(key, sc, oct, deg, flip, v, bass);
    assert.deepStrictEqual(b.pitches, a.pitches); assert.strictEqual(b.name, a.name); assert.strictEqual(b.roman, a.roman); n++;
  }
console.log('chords identical to the page:', n);

for (let m = 0; m < 32; m++){
  const h = { T: m&1, I: (m>>1)&1, M: (m>>2)&1, R: (m>>3)&1, P: (m>>4)&1 };
  assert.strictEqual(lens.degreeOf(h), web.degreeOf(h));
}
console.log('finger patterns identical to the page: 32');

// a synthetic hand in world space (cm), fingers along +y; folded fingers curl back to the palm
function hand(open, x){
  const v = (px, py) => ({ x: x + px, y: py, z: 0 });
  const finger = (px, isOpen) => isOpen ? [v(px,8), v(px,11), v(px,13.5), v(px,16)] : [v(px,8), v(px,10.5), v(px,8.5), v(px,6)];
  return {
    wrist: v(0,0),
    thumb: open.T ? [v(-2,2), v(-4,4), v(-6,5.5), v(-8,7)] : [v(-2,2), v(-3,4), v(-1.5,5.5), v(0.5,6.5)],
    index: finger(-3, open.I), mid: finger(-1, open.M), ring: finger(1, open.R), pinky: finger(3, open.P)
  };
}
const shot = (open, sx, sy) => lens.analyse(hand(open, 0), { x: sx, y: sy }, { x: sx, y: sy - 0.15 }, 0.5625);
for (let m = 0; m < 32; m++){
  const o = { T: m&1, I: (m>>1)&1, M: (m>>2)&1, R: (m>>3)&1, P: (m>>4)&1 }, r = shot(o, 0.3, 0.6);
  assert.deepStrictEqual([r.T,r.I,r.M,r.R,r.P], [o.T,o.I,o.M,o.R,o.P], 'pattern ' + m);
}
console.log('synthetic hand: all 32 finger patterns read correctly');
assert(Math.abs(shot({I:1}, 0.3, 0.6).tilt) < 1);
assert.strictEqual(shot({I:1}, 0.3, 0.9).height, 0); assert.strictEqual(shot({I:1}, 0.3, 0.1).height, 1);

// engine: left = four fingers (IV), right = index (triad) in C major -> F
const log = [];
const eng = new lens.Engine({ key: 0, scale: 'major', octave: 0 }, c => log.push(c ? c.name : 'off'));
const L = shot({I:1,M:1,R:1,P:1}, 0.25, 0.6), R = shot({I:1}, 0.75, 0.5);
eng.step([L, R], 0); eng.step([L, R], 40); assert.deepStrictEqual(log, []);        // not held long enough yet
eng.step([L, R], 90); assert.deepStrictEqual(log, ['F']);
eng.step([L], 200); assert.deepStrictEqual(log, ['F']);                            // short dropout is tolerated
eng.step([L], 400); eng.step([L], 500); assert.deepStrictEqual(log, ['F', 'off']);
eng.step([R, L], 600); eng.step([R, L], 700); assert.deepStrictEqual(log, ['F', 'off', 'F']);   // order of hands does not matter
console.log('engine: hold, dropout and left/right assignment behave like the page');

// synth: every preset stays finite and inside -1..1, and goes silent after release
for (let p = 0; p < lens.PRESETS.length; p++){
  const s = new lens.Synth(44100), buf = new Float32Array(2048); s.setPreset(p); s.level = 1;
  s.setChord([36,48,52,55,59,62]);
  let peak = 0, rms = 0, cnt = 0;
  for (let k = 0; k < 40; k++){ s.render(buf, 2048); for (const x of buf){ assert(Number.isFinite(x)); peak = Math.max(peak, Math.abs(x)); rms += x*x; cnt++; } }
  assert(peak < 1 && peak > 0.05, 'peak ' + peak);
  s.setChord(null); for (let k = 0; k < 40; k++) s.render(buf, 2048);
  assert.strictEqual(s.voices.length, 0); assert(buf.every(x => x === 0));
  console.log('synth ' + lens.PRESETS[p].name + ': peak ' + peak.toFixed(2) + ', rms ' + Math.sqrt(rms/cnt).toFixed(3) + ', silent after release');
}
const s = new lens.Synth(44100), big = new Float32Array(44100); s.setChord([48,52,55,59,62]);
const t0 = process.hrtime.bigint(); for (let k = 0; k < 10; k++) s.render(big, 44100);
console.log('synth speed: 10 s of a 5-note chord in ' + Number(process.hrtime.bigint() - t0)/1e6 + ' ms');
console.log('ALL PASS');
