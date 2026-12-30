// LOWK Hand Chords for Snapchat (Lens Studio 5 script).
// Left hand picks the chord, right hand plays it. Same rules as device/handchords.html.
// Setup: see snap/README.md.
//
//@input Component.ObjectTracking3D handA {"label":"Hand tracking (first)"}
//@input Component.ObjectTracking3D handB {"label":"Hand tracking (second)"}
//@input Component.Camera camera
//@input Asset.AudioTrackAsset audioOut {"label":"Audio Output asset"}
//@input Component.Text chordText {"label":"Chord text (optional)"}
//@input Component.Text hintText {"label":"Hint text (optional)"}
//@input int key = 0 {"widget":"combobox","values":[{"label":"C","value":0},{"label":"C#","value":1},{"label":"D","value":2},{"label":"D#","value":3},{"label":"E","value":4},{"label":"F","value":5},{"label":"F#","value":6},{"label":"G","value":7},{"label":"G#","value":8},{"label":"A","value":9},{"label":"A#","value":10},{"label":"B","value":11}]}
//@input string scale = "major" {"widget":"combobox","values":[{"label":"Major","value":"major"},{"label":"Minor","value":"minor"}]}
//@input int octave = 0 {"widget":"combobox","values":[{"label":"-1","value":-1},{"label":"0","value":0},{"label":"+1","value":1}]}
//@input int sound = 0 {"widget":"combobox","values":[{"label":"Pad","value":0},{"label":"Keys","value":1},{"label":"Organ","value":2},{"label":"Pluck","value":3}]}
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

// Small synth: each note is two detuned oscillators through a one-pole low-pass, with an envelope.
var PRESETS = [
  { name:'Pad',   wave:'saw',    detune:9,  attack:0.18,  release:0.6,  cutoff:1800, decay:0,   sustain:1 },
  { name:'Keys',  wave:'tri',    detune:3,  attack:0.005, release:0.35, cutoff:4000, decay:1.2, sustain:0.35 },
  { name:'Organ', wave:'square', detune:4,  attack:0.02,  release:0.12, cutoff:2600, decay:0,   sustain:1 },
  { name:'Pluck', wave:'saw',    detune:6,  attack:0.003, release:0.25, cutoff:3200, decay:0.4, sustain:0.08 }
];
function Synth(sampleRate){
  this.sr = sampleRate; this.voices = []; this.preset = PRESETS[0]; this.level = 0.8; this.smooth = 0.8;
}
Synth.prototype.setPreset = function(i){ this.preset = PRESETS[((i % PRESETS.length) + PRESETS.length) % PRESETS.length]; };
Synth.prototype.setChord = function(pitches){
  var want = pitches || [], i, v;
  for (i = 0; i < this.voices.length; i++){ v = this.voices[i]; if (want.indexOf(v.pitch) < 0) v.on = false; }
  for (i = 0; i < want.length; i++){
    var have = false;
    for (var k = 0; k < this.voices.length; k++) if (this.voices[k].pitch === want[i] && this.voices[k].on) have = true;
    if (!have){
      var f = 440 * Math.pow(2, (want[i]-69)/12), dt = Math.pow(2, this.preset.detune/1200);
      this.voices.push({ pitch: want[i], on: true, env: 0, peak: false, lp: 0, p1: 0, p2: Math.random(), i1: f/this.sr, i2: f*dt/this.sr });
    }
  }
};
function osc(wave, p){
  if (wave === 'saw') return 2*p - 1;
  if (wave === 'square') return p < 0.5 ? 0.7 : -0.7;
  return 4*Math.abs(p - 0.5) - 1;                            // tri
}
Synth.prototype.render = function(buf, n){
  var P = this.preset, sr = this.sr, i, k, v;
  var up = 1/(P.attack*sr), down = 1/(P.release*sr), dec = P.decay ? Math.exp(-1/(P.decay*sr)) : 1;
  var a = 1 - Math.exp(-2*Math.PI*P.cutoff/sr), g = 0.17;
  for (i = 0; i < n; i++) buf[i] = 0;
  for (k = this.voices.length-1; k >= 0; k--){
    v = this.voices[k];
    for (i = 0; i < n; i++){
      if (v.on){
        if (!v.peak){ v.env += up; if (v.env >= 1){ v.env = 1; v.peak = true; } }
        else if (P.decay) v.env = P.sustain + (v.env - P.sustain)*dec;
      } else { v.env -= down; if (v.env <= 0){ v.env = 0; break; } }
      v.p1 += v.i1; if (v.p1 >= 1) v.p1 -= 1;
      v.p2 += v.i2; if (v.p2 >= 1) v.p2 -= 1;
      v.lp += a * ((osc(P.wave, v.p1) + osc(P.wave, v.p2))*0.5 - v.lp);
      buf[i] += v.lp * v.env;
    }
    if (!v.on && v.env <= 0) this.voices.splice(k, 1);
  }
  for (i = 0; i < n; i++){
    this.smooth += (this.level - this.smooth)*0.0005;        // no clicks when the hand moves
    var x = buf[i]*g*(0.25 + 0.75*this.smooth);
    buf[i] = x/(1 + Math.abs(x));                            // soft limit, always inside -1..1
  }
};
/* ---- CORE-END ---- */

if (typeof script === 'undefined'){
  module.exports = { buildChord: buildChord, degreeOf: degreeOf, analyse: analyse, Engine: Engine, Synth: Synth, PRESETS: PRESETS, JOINTS: JOINTS, HOLD_MS: HOLD_MS, LOST_MS: LOST_MS };
} else {
  startLens();
}

function startLens(){
  var SR = 44100, MAX = 8192;
  var synth = new Synth(SR), buf = new Float32Array(MAX), shape = new vec3(0, 1, 1);
  var soundIdx = script.sound; synth.setPreset(soundIdx);
  var hintHold = 0;
  var cfg = { key: script.key, scale: script.scale, octave: script.octave };
  var engine = new Engine(cfg, function(chord){
    synth.setChord(chord ? chord.pitches : null);
    if (script.chordText) script.chordText.text = chord ? chord.name + '  ' + chord.roman : '';
  });

  var out = script.audioOut ? script.audioOut.control : null;
  if (out) out.sampleRate = SR; else print('Hand Chords: set the Audio Output asset on the script.');

  // one scene object per joint, per hand
  function rig(tracker){
    if (!tracker) return null;
    var mk = function(name){
      try { return { name: name, tf: tracker.createAttachmentPoint(name).getTransform() }; }
      catch (e){ print('Hand Chords: joint not found: ' + name); return null; }
    };
    var r = { tracker: tracker, wrist: mk(JOINTS.wrist) };
    ['thumb','index','mid','ring','pinky'].forEach(function(f){ r[f] = JOINTS[f].map(mk); });
    return r;
  }
  var rigs = [rig(script.handA), rig(script.handB)].filter(function(r){ return r; });
  if (!rigs.length) print('Hand Chords: set the two hand tracking components on the script.');

  function pos(j){ return j.tf.getWorldPosition(); }
  function read(r){
    if (!r.tracker.isTracking() || !r.wrist) return null;
    var j = { wrist: pos(r.wrist) }, ok = true;
    ['thumb','index','mid','ring','pinky'].forEach(function(f){
      j[f] = r[f].map(function(p){ if (!p){ ok = false; return null; } return pos(p); });
    });
    if (!ok) return null;
    var cam = script.camera, ar = cam.aspect || 0.5625;
    return analyse(j, cam.worldSpaceToScreenSpace(j.wrist), cam.worldSpaceToScreenSpace(j.mid[0]), ar);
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

  script.createEvent('UpdateEvent').bind(function(){
    var hands = [];
    for (var i = 0; i < rigs.length; i++){ var h = read(rigs[i]); if (h) hands.push(h); }
    engine.step(hands, getTime()*1000);
    synth.level = engine.level;
    if (script.hintText && getTime() > hintHold){
      script.hintText.text = engine.curDeg === null ? 'Left hand: 1-5 fingers' : (!engine.R ? 'Right hand: open fingers' : '');
    }
    if (out){
      var n = Math.min(out.getPreferredFrameSize(), MAX);
      if (n > 0){ synth.render(buf, n); shape.x = n; out.enqueueAudioFrame(buf, shape); }
    }
  });

  if (script.tapChangesSound){
    script.createEvent('TapEvent').bind(function(){
      soundIdx = (soundIdx + 1) % PRESETS.length; synth.setPreset(soundIdx);
      if (script.hintText){ script.hintText.text = 'Sound: ' + PRESETS[soundIdx].name; hintHold = getTime() + 1.5; }
    });
  }
}
