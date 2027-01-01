// LOWK Hand Chords for Snapchat (Lens Studio 5 script).
// Left hand picks the chord, right hand plays it. Same rules as device/handchords.html.
// Setup: see snap/README.md.
//
//@input Component.ObjectTracking3D handA {"label":"Hand tracking (first)"}
//@input Component.ObjectTracking3D handB {"label":"Hand tracking (second)"}
//@input Component.Camera camera
//@input Asset.AudioTrackAsset audioOut {"label":"Audio Output asset"}
//@input Component.Text chordText {"label":"Chord name text (optional)"}
//@input Component.Text detailText {"label":"Chord detail text (optional)"}
//@input Component.Text[] degreeTexts {"label":"Degree strip I..VII (optional)"}
//@input Component.Text soundText {"label":"Sound name text (optional)"}
//@input Component.Text hintText {"label":"Hint text (optional)"}
//@input Component.Text guideText {"label":"Start guide text (optional)"}
//@input Component.Text helpButton {"label":"Help button text (optional)"}
//@input Component.Text helpText {"label":"Help panel text (optional)"}
//@input Component.Text cleanButton {"label":"Hide/show button text (optional)"}
//@input Component.Text keyButton {"label":"Key button text (optional)"}
//@input bool drawHands = true {"label":"Draw hands"}
//@input Asset.RenderMesh handMesh {"label":"Hand mesh (1 cm box)","showIf":"drawHands"}
//@input Asset.Material leftMaterial {"label":"Left hand material","showIf":"drawHands"}
//@input Asset.Material rightMaterial {"label":"Right hand material","showIf":"drawHands"}
//@input int key = 0 {"widget":"combobox","values":[{"label":"C","value":0},{"label":"C#","value":1},{"label":"D","value":2},{"label":"D#","value":3},{"label":"E","value":4},{"label":"F","value":5},{"label":"F#","value":6},{"label":"G","value":7},{"label":"G#","value":8},{"label":"A","value":9},{"label":"A#","value":10},{"label":"B","value":11}]}
//@input string scale = "major" {"widget":"combobox","values":[{"label":"Major","value":"major"},{"label":"Minor","value":"minor"}]}
//@input int octave = 0 {"widget":"combobox","values":[{"label":"-1","value":-1},{"label":"0","value":0},{"label":"+1","value":1}]}
//@input int sound = 0 {"widget":"combobox","values":[{"label":"Pad","value":0},{"label":"Keys","value":1},{"label":"Strings","value":2},{"label":"Organ","value":3},{"label":"Harp","value":4}]}
//@input bool tapChangesSound = true
//@input bool debugJoints = false {"label":"Print joint check"}

/* ---- CORE-BEGIN (no Lens Studio APIs; runs in node for the tests) ---- */
var NOTE = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'];
var SCALES = { major:[0,2,4,5,7,9,11], minor:[0,2,3,5,7,8,10] };
var ROMAN = ['I','II','III','IV','V','VI','VII'];
var HOLD_MS = 80;        // a gesture must be stable this long before it plays
var LOST_MS = 250;       // right hand may vanish this long before notes stop

// Joint names of the Hand Tracking 3D asset. Lower number = closer to the wrist, 3 = fingertip.
// If the joint check prints a name as missing, copy the right one from the Attachment Points list.
var JOINTS = {
  wrist: 'wrist',
  thumb: ['thumb-0','thumb-1','thumb-2','thumb-3'],
  index: ['index-0','index-1','index-2','index-3'],
  mid:   ['mid-0','mid-1','mid-2','mid-3'],
  ring:  ['ring-0','ring-1','ring-2','ring-3'],
  pinky: ['pinky-0','pinky-1','pinky-2','pinky-3']
};

// deg 0..6, voicing 1..4 (triad, 1st inversion, 7th, 9th)
function buildChord(key, scaleName, oct, deg, flip, voicing, bass){
  var sc = SCALES[scaleName];
  var base = 48 + key + 12*oct;
  var sp = function(i){ return base + sc[i%7] + 12*Math.floor(i/7); };
  var r = sp(deg), t = sp(deg+2), f = sp(deg+4), s = sp(deg+6);
  if (flip){
    if (t-r === 4){ t = r+3; s = r+10; }
    else { t = r+4; if (f-r === 6) f = r+7; }
  }
  var third = t-r, fifth = f-r, sev = s-r;
  var dim = third === 3 && fifth === 6;
  var suffix, pitches;
  if (voicing <= 2){
    suffix = dim ? 'dim' : (third === 3 ? 'm' : '');
    pitches = voicing === 1 ? [r,t,f] : [t,f,r+12];
    if (voicing === 2) suffix += '/' + NOTE[t%12];
  } else {
    var nine = voicing === 4;
    if (dim) suffix = 'm7b5';
    else if (third === 4) suffix = sev === 11 ? (nine?'maj9':'maj7') : (nine?'9':'7');
    else suffix = sev === 10 ? (nine?'m9':'m7') : 'm(maj7)';
    pitches = nine ? [r,t,f,s,r+14] : [r,t,f,s];
  }
  if (bass) pitches = [r-12].concat(pitches);
  var roman = (third === 3 ? ROMAN[deg].toLowerCase() : ROMAN[deg]) + (dim ? '\u00b0' : '');
  return { pitches: pitches, name: NOTE[r%12] + suffix, roman: roman };
}

// which chord degree a set of extended fingers means (null = fist)
function degreeOf(h){
  if (h.T && h.P && !h.I && !h.M && !h.R) return 5;          // thumb + pinky = VI
  if (h.I && h.P && !h.M && !h.R) return 6;                  // index + pinky = VII
  var c = h.T + h.I + h.M + h.R + h.P;
  return c ? c-1 : null;                                     // 1..5 fingers = I..V
}

function dist(a, b){ var x = a.x-b.x, y = a.y-b.y, z = a.z-b.z; return Math.sqrt(x*x + y*y + z*z); }

// One hand. j: world positions {wrist, thumb[4], index[4], mid[4], ring[4], pinky[4]} as {x,y,z}.
// s0, s9: wrist and middle-finger root on screen (0..1, top-left origin, as shown to the user).
// ar: screen width / height.
function analyse(j, s0, s9, ar){
  var ext = function(f){ return dist(j.wrist, f[3]) > dist(j.wrist, f[1])*1.2 ? 1 : 0; };
  return {
    T: dist(j.thumb[3], j.pinky[0]) > dist(j.thumb[1], j.pinky[0])*1.25 ? 1 : 0,
    I: ext(j.index), M: ext(j.mid), R: ext(j.ring), P: ext(j.pinky),
    tilt: Math.atan2((s9.x-s0.x)*ar, -(s9.y-s0.y)) * 180/Math.PI,
    height: Math.min(1, Math.max(0, (0.9-s0.y)/0.8)),
    sx: (s0.x+s9.x)/2
  };
}

// Per-frame gesture logic: left/right by screen position, debounce, chord change callback.
function Engine(cfg, onChord){
  this.cfg = cfg; this.onChord = onChord;
  this.curDeg = null; this.curFlip = false; this.level = 0.8;
  this.cand = 'off'; this.candT = 0; this.live = 'off'; this.lastR = -1e9;
  this.L = null; this.R = null;
}
Engine.prototype.step = function(hands, now){
  var L = null, R = null;
  if (hands.length >= 2){ hands.sort(function(a,b){ return a.sx-b.sx; }); L = hands[0]; R = hands[hands.length-1]; }
  else if (hands.length === 1){ if (hands[0].sx < 0.5) L = hands[0]; else R = hands[0]; }
  this.L = L; this.R = R;
  if (L){ var d = degreeOf(L); if (d !== null){ this.curDeg = d; this.curFlip = Math.abs(L.tilt) > 30; } }
  var want;
  if (R){
    this.lastR = now; this.level = R.height;
    var voicing = R.I + R.M + R.R + R.P;
    want = (voicing && this.curDeg !== null) ? [this.curDeg, +this.curFlip, voicing, R.T].join('|') : 'off';
  } else {
    want = (now-this.lastR < LOST_MS) ? this.cand : 'off';
  }
  if (want !== this.cand){ this.cand = want; this.candT = now; }
  if (this.cand !== this.live && now-this.candT >= HOLD_MS){ this.live = this.cand; this.apply(); }
};
Engine.prototype.apply = function(){
  if (this.live === 'off'){ this.onChord(null); return; }
  var p = this.live.split('|').map(Number), c = this.cfg;
  this.onChord(buildChord(c.key, c.scale, c.octave, p[0], !!p[1], p[2], !!p[3]));
};

// Synth: each note is up to four oscillators (saw with anti-aliasing, triangle, sine) through a two-pole
// low-pass with its own envelope, optional vibrato, then a small room reverb for the whole chord.
// osc: [wave, cents, gain, k]; k = 2 or 3 makes that partial fade faster than the note (bell-like attack).
// fenv: how far the filter opens with the envelope. vib: [rate Hz, depth cents]. verb: reverb send.
var PRESETS = [
  { name:'Pad',     osc:[['saw',-9,.5],['saw',9,.5],['tri',-1200,.45]],                    attack:.4,   decay:0,   sustain:1,  release:.9, cutoff:1300, fenv:.6,  vib:[.4,6],   verb:.5,  lvl:1 },
  { name:'Keys',    osc:[['sine',0,1],['sine',1200,.35,2],['sine',2786,.12,3]],            attack:.012, decay:1.5, sustain:.2, release:.45, cutoff:5000, fenv:0,   vib:null,     verb:.3,  lvl:1.3 },
  { name:'Strings', osc:[['saw',-12,.45],['saw',10,.45],['saw',1200,.12]],                 attack:.5,   decay:0,   sustain:1,  release:.8, cutoff:2300, fenv:.25, vib:[5.2,10], verb:.45, lvl:.9 },
  { name:'Organ',   osc:[['organ',0,1]], attack:.03,  decay:0,   sustain:1,  release:.2, cutoff:7000, fenv:0,   vib:[6.5,5],  verb:.3,  lvl:1 },
  { name:'Harp',    osc:[['tri',0,1],['sine',1200,.4,2],['sine',1902,.18,3]],              attack:.01,  decay:1,   sustain:0,  release:.5, cutoff:2400, fenv:1.2, vib:null,     verb:.45, lvl:1.4 }
];
var TBL = 2048;
var SINE = new Float32Array(TBL), TRI = new Float32Array(TBL), ORGAN = new Float32Array(TBL), SAWS = [];
for (var si = 0; si < TBL; si++){ SINE[si] = Math.sin(2*Math.PI*si/TBL); TRI[si] = 4*Math.abs(si/TBL - 0.5) - 1; }
for (si = 0; si < TBL; si++)                                // organ: partials 1, 2, 3, 4 in one wave (one oscillator, not four)
  ORGAN[si] = (SINE[si] + .6*SINE[(2*si) & (TBL-1)] + .4*SINE[(3*si) & (TBL-1)] + .25*SINE[(4*si) & (TBL-1)]) / 2.25;
(function(){                                                // anti-aliased saws: SAWS[h] holds harmonics 1..2^h
  var acc = new Float32Array(TBL), done = 0;
  for (var h = 0; h <= 9; h++){
    for (var k = done + 1; k <= (1 << h); k++){
      var c = -2/(Math.PI*k);
      for (var i = 0; i < TBL; i++) acc[i] += c*SINE[(k*i) & (TBL-1)];
    }
    done = 1 << h; SAWS.push(new Float32Array(acc));
  }
})();
var MAX_VOICES = 12, BLOCK = 32, FADE = 0.03;     // FADE: seconds for a stolen note to fade out
function table(wave, freq, sr){
  if (wave === 'sine') return SINE;
  if (wave === 'tri') return TRI;
  if (wave === 'organ') return ORGAN;
  var h = Math.floor(Math.log(Math.max(1, sr*0.45/freq))/Math.LN2);
  return SAWS[Math.max(0, Math.min(9, h))];
}

function Synth(sampleRate){
  this.sr = sampleRate; this.voices = []; this.level = 0.8; this.smooth = 0.8;
  var sc = sampleRate/44100, mk = function(n){ return { b: new Float32Array(Math.max(1, Math.round(n*sc))), i: 0, f: 0 }; };
  this.combs = [mk(1116), mk(1188), mk(1277), mk(1356)];
  this.alls = [mk(556), mk(441)];
  this.tail = 0;                                            // samples of reverb left after the last voice ends
  this.tmp = new Float32Array(BLOCK); this.wet = new Float32Array(8192);
  this.setPreset(0);
}
Synth.prototype.setPreset = function(i){
  this.preset = PRESETS[((i % PRESETS.length) + PRESETS.length) % PRESETS.length];
  this.filt = this.preset.osc.some(function(o){ return o[0] === 'saw' || o[0] === 'tri'; });   // sine sounds need no filter
};
Synth.prototype.setChord = function(pitches){
  var want = pitches || [], i, v, P = this.preset;
  for (i = 0; i < this.voices.length; i++){ v = this.voices[i]; if (want.indexOf(v.pitch) < 0) v.on = false; }
  for (i = 0; i < want.length; i++){
    var have = null, fading = null;
    for (var k = 0; k < this.voices.length; k++){
      var u = this.voices[k];
      if (u.pitch !== want[i] || u.kill) continue;
      if (u.on) have = u; else if (!fading || u.env > fading.env) fading = u;
    }
    if (have) continue;
    if (fading){ fading.on = true; fading.peak = false; continue; }   // same note again: carry on from where it is, no restart
    var f = 440 * Math.pow(2, (want[i]-69)/12), o = P.osc, norm = 0, n = o.length;
    v = { pitch: want[i], on: true, kill: false, env: 0, peak: false, lp1: 0, lp2: 0, vph: Math.random(), n: n,
          tb: [], g: new Float32Array(n), k: new Int8Array(n), ph: new Float64Array(n), inc: new Float64Array(n) };
    for (var j = 0; j < n; j++){
      var fj = f * Math.pow(2, o[j][1]/1200);
      v.tb.push(table(o[j][0], fj, this.sr)); v.g[j] = o[j][2]; v.k[j] = o[j][3] || 1; norm += o[j][2];
      v.ph[j] = Math.random(); v.inc[j] = fj / this.sr;
    }
    for (j = 0; j < n; j++) v.g[j] /= norm;
    this.voices.push(v);
  }
  var live = 0;
  for (i = 0; i < this.voices.length; i++) if (!this.voices[i].kill) live++;
  for (i = 0; i < this.voices.length && live > MAX_VOICES; i++){   // too many: quickly fade the oldest fading notes
    v = this.voices[i];
    if (!v.on && !v.kill){ v.kill = true; live--; }
  }
};
// Written for slow phones (no JIT): the envelope, vibrato and filter move once per BLOCK samples
// (ramped linearly in between), the inner loops touch only local variables and typed arrays.
Synth.prototype.render = function(buf, n){
  var P = this.preset, sr = this.sr, tmp = this.tmp, i, j, v, s0, L;
  var up = 1/(P.attack*sr), down = 1/(P.release*sr), fast = 1/(FADE*sr), filt = this.filt;
  for (i = 0; i < n; i++) buf[i] = 0;
  for (var vi = this.voices.length-1; vi >= 0; vi--){
    v = this.voices[vi];
    var dead = false;
    for (s0 = 0; s0 < n; s0 += BLOCK){
      L = Math.min(BLOCK, n - s0);
      var e0 = v.env, e1, held = v.on && !v.kill;
      if (held){
        if (!v.peak){ e1 = e0 + up*L; if (e1 >= 1){ e1 = 1; v.peak = true; } }
        else e1 = P.decay ? P.sustain + (e0 - P.sustain)*Math.exp(-L/(P.decay*sr)) : e0;
      } else { e1 = e0 - (v.kill ? fast : down)*L; if (e1 < 0) e1 = 0; }
      v.env = e1;
      var em = 0.5*(e0 + e1), m = 1;
      if (P.vib){ v.vph += P.vib[0]*L/sr; if (v.vph >= 1) v.vph -= 1; m = 1 + P.vib[1]*0.000578*SINE[(v.vph*TBL)|0]; }
      for (i = 0; i < L; i++) tmp[i] = 0;
      for (j = 0; j < v.n; j++){
        var tb = v.tb[j], p = v.ph[j], inc = v.inc[j]*m, kk = v.k[j];
        var g = v.g[j] * (kk === 2 ? em : (kk === 3 ? em*em : 1));
        for (i = 0; i < L; i++){ p += inc; if (p >= 1) p -= 1; tmp[i] += tb[(p*TBL)|0]*g; }
        v.ph[j] = p;
      }
      var de = (e1 - e0)/L, e = e0;
      if (filt){
        var cut = Math.min(P.cutoff*(1 + P.fenv*em), sr*0.45), a = 1 - Math.exp(-2*Math.PI*cut/sr), l1 = v.lp1, l2 = v.lp2;
        for (i = 0; i < L; i++){ l1 += a*(tmp[i] - l1); l2 += a*(l1 - l2); e += de; buf[s0+i] += l2*e; }
        v.lp1 = l1; v.lp2 = l2;
      } else {
        for (i = 0; i < L; i++){ e += de; buf[s0+i] += tmp[i]*e; }
      }
      if (!held && e1 === 0){ dead = true; break; }
    }
    if (dead) this.voices.splice(vi, 1);
  }
  // room reverb (four combs, two all-passes); cleared to exact silence once the tail has rung out
  if (this.voices.length) this.tail = Math.round(0.9*sr);
  if (this.tail > 0){
    if (this.wet.length < n) this.wet = new Float32Array(n);
    var wet = this.wet, send = P.verb*0.22, C = this.combs, A = this.alls;
    for (i = 0; i < n; i++) wet[i] = 0;
    for (j = 0; j < 4; j++){
      var cb = C[j].b, ci = C[j].i, cf = C[j].f, cl = cb.length;
      for (i = 0; i < n; i++){
        var y = cb[ci];
        cf = y*0.75 + cf*0.25;                              // damping
        cb[ci] = buf[i]*send + cf*0.8; if (++ci >= cl) ci = 0;
        wet[i] += y;
      }
      C[j].i = ci; C[j].f = cf;
    }
    for (j = 0; j < 2; j++){
      var ab = A[j].b, ai = A[j].i, al = ab.length;
      for (i = 0; i < n; i++){
        var x = wet[i], d = ab[ai];
        ab[ai] = x + d*0.5; if (++ai >= al) ai = 0;
        wet[i] = d - x*0.5;
      }
      A[j].i = ai;
    }
    for (i = 0; i < n; i++) buf[i] += wet[i]*0.225;
    if (!this.voices.length){
      this.tail -= n;
      if (this.tail <= 0){                                  // 0.9 s on, the tail is far below hearing
        for (j = 0; j < 4; j++){ C[j].b.fill(0); C[j].f = 0; }
        for (j = 0; j < 2; j++) A[j].b.fill(0);
        for (i = 0; i < n; i++) buf[i] = 0;
      }
    }
  }
  var g2 = 0.2*P.lvl, lv = this.level, sm = this.smooth;
  for (i = 0; i < n; i++){
    sm += (lv - sm)*0.0005;                                 // no clicks when the hand moves
    var x2 = buf[i]*g2*(0.25 + 0.75*sm);
    buf[i] = x2/(1 + Math.abs(x2));                         // soft limit, always inside -1..1
  }
  this.smooth = sm;
};
/* ---- CORE-END ---- */

if (typeof script === 'undefined'){
  module.exports = { buildChord: buildChord, degreeOf: degreeOf, analyse: analyse, Engine: Engine, Synth: Synth, PRESETS: PRESETS, JOINTS: JOINTS, HOLD_MS: HOLD_MS, LOST_MS: LOST_MS };
} else {
  startLens();
}

function startLens(){
  var SR = 44100, MAX = 8192, LEAD = 2048, primed = false;   // LEAD: ~46 ms of sound kept queued ahead
  // the synth runs at half rate (half the work on a phone); every second output sample is interpolated
  var half = new Float32Array(MAX/2), prevS = 0;
  var synth = new Synth(SR/2), buf = new Float32Array(MAX), shape = new vec3(0, 1, 1);
  var soundIdx = script.sound; synth.setPreset(soundIdx);
  var cfg = { key: script.key, scale: script.scale, octave: script.octave };
  var LIME = [0.706, 0.949, 0.239], PINK = [1, 0.310, 0.722], NAVY = [0.027, 0.043, 0.180];
  var VOICING = ['', 'TRIAD', 'INVERSION', '7TH', '9TH'];
  var lastChord = null;
  var engine = new Engine(cfg, function(chord){
    synth.setChord(chord ? chord.pitches : null);
    if (chord) lastChord = chord;
  });

  var out = script.audioOut ? script.audioOut.control : null;
  if (out) out.sampleRate = SR; else print('Hand Chords: set the Audio Output asset on the script.');

  /* ---- text helpers ---- */
  function col(c, a){ return new vec4(c[0], c[1], c[2], a); }
  function paint(t, fg, fa, bg, ba){
    if (!t) return;
    t.textFill.color = col(fg, fa);
    if (bg) t.backgroundSettings.fill.color = col(bg, ba);
  }
  function say(t, str){ if (t && t.text !== str) t.text = str; }

  /* ---- hand tracking: one scene object per joint, per hand ---- */
  var FINGERS = { t: 'thumb', i: 'index', m: 'mid', r: 'ring', p: 'pinky' };
  var BONES = ['w-t0','t0-t1','t1-t2','t2-t3', 'w-i0','i0-i1','i1-i2','i2-i3', 'm0-m1','m1-m2','m2-m3',
               'r0-r1','r1-r2','r2-r3', 'w-p0','p0-p1','p1-p2','p2-p3', 'i0-m0','m0-r0','r0-p0'];
  var DOT = 0.6, BONE = 0.3;                                // sizes in cm
  function rig(tracker){
    if (!tracker) return null;
    // Attachment mode puts each joint object on its joint; the default (ProportionsAndPose) leaves them all at the hand's centre.
    try { tracker.trackingMode = ObjectTracking3D.TrackingMode.Attachment; } catch (e){ print('Hand Chords: could not set Attachment tracking mode'); }
    var mk = function(name){
      try { return { name: name, tf: tracker.createAttachmentPoint(name).getTransform() }; }
      catch (e){ print('Hand Chords: joint not found: ' + name); return null; }
    };
    var r = { tracker: tracker, wrist: mk(JOINTS.wrist), shown: false, mat: null, dots: [], bones: [] };
    ['thumb','index','mid','ring','pinky'].forEach(function(f){ r[f] = JOINTS[f].map(mk); });
    return r;
  }
  var rigs = [rig(script.handA), rig(script.handB)].filter(function(r){ return r; });
  if (!rigs.length) print('Hand Chords: set the two hand tracking components on the script.');
  function joint(r, code){ return code === 'w' ? r.wrist : r[FINGERS[code[0]]][+code[1]]; }

  var drawing = script.drawHands && script.handMesh && script.leftMaterial && script.rightMaterial;
  if (drawing){
    var layer = script.getSceneObject().layer;
    var piece = function(name){
      var o = global.scene.createSceneObject(name); o.layer = layer; o.enabled = false;
      var mv = o.createComponent('Component.RenderMeshVisual'); mv.mesh = script.handMesh;
      return { o: o, tf: o.getTransform(), mv: mv };
    };
    rigs.forEach(function(r, n){
      var codes = ['w'];
      'timrp'.split('').forEach(function(f){ for (var k = 0; k < 4; k++) codes.push(f + k); });
      codes.forEach(function(c){ var p = piece('Hand ' + n + ' joint ' + c); p.j = joint(r, c); r.dots.push(p); });
      BONES.forEach(function(b){
        var ends = b.split('-'), p = piece('Hand ' + n + ' bone ' + b);
        p.a = joint(r, ends[0]); p.b = joint(r, ends[1]); r.bones.push(p);
      });
    });
  }
  function showRig(r, on, mat){
    if (!drawing) return;
    if (on !== r.shown){ r.shown = on; r.dots.concat(r.bones).forEach(function(p){ p.o.enabled = on; }); }
    if (on && mat !== r.mat){ r.mat = mat; r.dots.concat(r.bones).forEach(function(p){ p.mv.mainMaterial = mat; }); }
  }
  function drawRig(r){
    var camT = script.camera.getTransform(), face = camT.getWorldRotation(), back = camT.back;
    var dotScale = new vec3(DOT, DOT, DOT);
    r.dots.forEach(function(p){
      if (!p.j) return;
      p.tf.setWorldPosition(p.j.tf.getWorldPosition()); p.tf.setWorldRotation(face); p.tf.setWorldScale(dotScale);
    });
    r.bones.forEach(function(p){
      if (!p.a || !p.b) return;
      var a = p.a.tf.getWorldPosition(), b = p.b.tf.getWorldPosition(), d = b.sub(a), len = d.length;
      if (len < 1e-4) return;
      p.tf.setWorldPosition(a.add(b).uniformScale(0.5));
      p.tf.setWorldRotation(quat.lookAt(d.uniformScale(1/len), back));
      p.tf.setWorldScale(new vec3(BONE, BONE, len));
    });
  }

  function pos(j){ return j.tf.getWorldPosition(); }
  function read(r){
    if (!r.tracker.isTracking() || !r.wrist) return null;
    var j = { wrist: pos(r.wrist) }, ok = true;
    ['thumb','index','mid','ring','pinky'].forEach(function(f){
      j[f] = r[f].map(function(p){ if (!p){ ok = false; return null; } return pos(p); });
    });
    if (!ok) return null;
    var cam = script.camera, ar = cam.aspect || 0.5625;
    var h = analyse(j, cam.worldSpaceToScreenSpace(j.wrist), cam.worldSpaceToScreenSpace(j.mid[0]), ar);
    h.rig = r;
    return h;
  }

  if (script.debugJoints){
    var checked = false;
    script.createEvent('UpdateEvent').bind(function(){
      if (checked) return;
      rigs.forEach(function(r, n){
        if (!r.tracker.isTracking()) return;
        checked = true;
        var names = [JOINTS.wrist].concat(JOINTS.thumb, JOINTS.index, JOINTS.mid, JOINTS.ring, JOINTS.pinky);
        var bad = names.filter(function(nm){ return !r.tracker.isAttachmentPointTracking(nm); });
        print('Hand Chords: hand ' + n + (bad.length ? ' joints not tracking: ' + bad.join(', ') : ' all joints tracking'));
      });
    });
  }

  /* ---- on-screen parts ---- */
  var degs = script.degreeTexts || [];
  var baseRoman = [];
  function romans(){
    baseRoman = [];
    for (var d = 0; d < 7; d++) baseRoman.push(buildChord(cfg.key, cfg.scale, cfg.octave, d, false, 1, false).roman);
    stripKey = '';                                           // redraw the strip
  }
  var stripKey = '';
  function pad(r){ var t = r; while (t.length < 4) t = t.length % 2 ? t + '\u00a0' : '\u00a0' + t; return t; }   // equal-width boxes (monospace)
  function drawStrip(sel, playing, roman){
    var k = sel + '|' + playing + '|' + roman;
    if (k === stripKey) return; stripKey = k;
    for (var i = 0; i < degs.length && i < 7; i++){
      var t = degs[i]; if (!t) continue;
      if (i === playing){ say(t, pad(roman)); paint(t, NAVY, 1, PINK, 1); }
      else if (i === sel){ say(t, pad(baseRoman[i])); paint(t, NAVY, 1, LIME, 1); }
      else { say(t, pad(baseRoman[i])); paint(t, LIME, 0.55, NAVY, 0.8); }
    }
  }
  function showSound(){ say(script.soundText, 'SOUND: ' + PRESETS[soundIdx].name.toUpperCase()); }
  showSound();
  romans();
  // key: the KEY button steps C, C#, D ... B; tapping the chord name swaps major and minor
  function showKey(){ say(script.keyButton, 'KEY ' + NOTE[cfg.key] + (cfg.scale === 'minor' ? 'm' : '')); }
  function keyChanged(){ romans(); showKey(); if (engine.live !== 'off') engine.apply(); }
  showKey();
  var flash = 0;                                             // seconds left of the sound-change highlight
  var cardKey = '';

  var guide = script.guideText, guideA = guide ? 1 : 0, bothFor = 0, noneFor = 0;
  function setGuide(a){
    if (!guide) return;
    guideA = a;
    guide.enabled = a > 0.01;
    paint(guide, LIME, a, NAVY, a);
    guide.dropshadowSettings.fill.color = col(PINK, a);
  }
  setGuide(guideA);

  // help panel and clean view (only the chord name stays)
  var helpOpen = false, clean = false;
  function shown(t, on){ if (t) t.getSceneObject().enabled = on; }
  function hit(t, p){
    if (!t || !t.getSceneObject().enabled) return false;
    var st = t.getSceneObject().getComponent('Component.ScreenTransform');
    return !!st && st.containsScreenPoint(p);
  }
  function layout(){
    var full = !clean;
    shown(script.detailText, full); shown(script.soundText, full); shown(script.hintText, full && !helpOpen);
    degs.forEach(function(t){ shown(t, full && !helpOpen); });
    shown(script.helpText, helpOpen && full);
    shown(script.helpButton, full); shown(script.keyButton, full);
    if (!full || helpOpen) setGuide(0);
    say(script.cleanButton, clean ? 'SHOW' : 'HIDE');
    if (script.helpButton) paint(script.helpButton, helpOpen ? NAVY : LIME, 1, helpOpen ? LIME : NAVY, 1);
  }
  layout();

  script.createEvent('UpdateEvent').bind(function(){
    var dt = getDeltaTime(), hands = [];
    for (var i = 0; i < rigs.length; i++){ var h = read(rigs[i]); if (h) hands.push(h); }
    engine.step(hands, getTime()*1000);
    synth.level = engine.level;

    // hands: lime = left (picks the chord), pink = right (plays it)
    rigs.forEach(function(r){
      var mat = engine.L && engine.L.rig === r ? script.leftMaterial : (engine.R && engine.R.rig === r ? script.rightMaterial : null);
      showRig(r, !!mat && !clean, mat);
      if (mat && drawing && !clean) drawRig(r);
    });

    // chord card
    var live = engine.live !== 'off', parts = live ? engine.live.split('|') : null;
    if (script.chordText){
      say(script.chordText, lastChord ? lastChord.name : 'HAND CHORDS');
      var ca = live || !lastChord ? 1 : 0.35, ck = (lastChord ? 72 : 46) + '|' + ca;
      if (ck !== cardKey){                                     // touch the text only when it changes (keeps frames even)
        cardKey = ck;
        script.chordText.size = lastChord ? 72 : 46;
        paint(script.chordText, LIME, ca, null);
        script.chordText.dropshadowSettings.fill.color = col(PINK, ca === 1 ? 1 : 0);
      }
    }
    say(script.detailText, live ? VOICING[+parts[2]] + (parts[3] === '1' ? ' + BASS' : '') : '');
    drawStrip(engine.curDeg === null ? -1 : engine.curDeg, live ? +parts[0] : -1, live && lastChord ? lastChord.roman : '');

    // sound label
    if (flash > 0){ flash -= dt; paint(script.soundText, NAVY, 1, PINK, 1); if (flash <= 0){ paint(script.soundText, LIME, 1, NAVY, 1); if (clean) shown(script.soundText, false); } }

    // start guide: fades once both hands are up or a chord plays; comes back after 12 s with no hands
    if (guide && !clean && !helpOpen){
      bothFor = (engine.L && engine.R) ? bothFor + dt : 0;
      noneFor = hands.length ? 0 : noneFor + dt;
      if (guideA > 0 && (live || bothFor > 1.5)) setGuide(Math.max(0, guideA - dt*2));
      else if (guideA < 1 && noneFor > 12) setGuide(Math.min(1, guideA + dt*2));
    }

    // hint
    if (script.hintText){
      say(script.hintText, guideA > 0.05 || live || helpOpen ? '' :
        engine.curDeg === null ? 'LEFT HAND: SHOW 1-5 FINGERS' : (!engine.R ? 'RIGHT HAND: OPEN FINGERS TO PLAY' : 'OPEN RIGHT-HAND FINGERS'));
    }

    if (out){
      // render all the output asks for (in pieces if a slow frame asks for a lot), plus a one-time
      // lead of LEAD samples so one late frame never leaves the speaker without sound (a click)
      var need = out.getPreferredFrameSize();
      if (need > 0 && !primed){ need += LEAD; primed = true; }
      need += need & 1;                                      // whole pairs
      while (need > 0){
        var n = Math.min(need, MAX), m = n >> 1;
        synth.render(half, m);
        for (var q = 0; q < m; q++){ var y = half[q]; buf[2*q] = 0.5*(prevS + y); buf[2*q+1] = y; prevS = y; }
        shape.x = n; out.enqueueAudioFrame(buf, shape);
        need -= n;
      }
    }
  });

  script.createEvent('TapEvent').bind(function(ev){
    var p = ev.getTapPosition();
    if (hit(script.cleanButton, p)){ clean = !clean; if (clean) helpOpen = false; layout(); return; }
    if (hit(script.helpButton, p)){ helpOpen = !helpOpen; layout(); return; }
    if (hit(script.keyButton, p)){ cfg.key = (cfg.key + 1) % 12; keyChanged(); return; }
    if (!helpOpen && hit(script.chordText, p)){ cfg.scale = cfg.scale === 'minor' ? 'major' : 'minor'; keyChanged(); return; }
    if (helpOpen){ helpOpen = false; layout(); return; }          // a tap anywhere closes help
    if (script.tapChangesSound){
      soundIdx = (soundIdx + 1) % PRESETS.length; synth.setPreset(soundIdx);
      showSound(); flash = 0.6; shown(script.soundText, true);   // in clean view the name shows briefly
    }
  });
}
