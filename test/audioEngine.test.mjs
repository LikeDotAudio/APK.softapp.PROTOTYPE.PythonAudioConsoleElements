// Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
// MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
//
// The channel strip's Web Audio graph, wired against a fake AudioContext:
// source -> low shelf -> peaking -> high shelf -> panner -> gain -> analyser -> out.
// Runs on the BUILT dist/ (what index.html loads), so `npm test` builds first.
import { test } from 'node:test';
import assert from 'node:assert/strict';

class Param {
  constructor() { this.value = 0; this.set = []; }
  setValueAtTime(v, t) { this.value = v; this.set.push([v, t]); }
}
class Node {
  constructor(kind) { this.kind = kind; this.out = []; this.started = false; }
  connect(n) { this.out.push(n); return n; }
  disconnect() { this.out = []; }
  start() { this.started = true; }
  stop() { this.started = false; }
}
class FakeContext {
  constructor() { this.state = 'running'; this.currentTime = 0; this.sampleRate = 8; this.destination = new Node('destination'); this.made = []; }
  mk(kind, extra = {}) { const n = Object.assign(new Node(kind), extra); this.made.push(n); return n; }
  createGain() { return this.mk('gain', { gain: new Param() }); }
  createStereoPanner() { return this.mk('panner', { pan: new Param() }); }
  createBiquadFilter() { return this.mk('biquad', { type: '', frequency: new Param(), Q: new Param(), gain: new Param() }); }
  createAnalyser() { return this.mk('analyser', { fftSize: 0, frequencyBinCount: 4, getByteTimeDomainData(a) { a.set([128, 255, 128, 1]); } }); }
  createOscillator() { return this.mk('osc', { type: '', frequency: new Param() }); }
  createBuffer(_c, n) { const d = new Float32Array(n); return { getChannelData: () => d }; }
  createBufferSource() { return this.mk('noise', { buffer: null, loop: false }); }
  resume() { this.state = 'running'; }
}
globalThis.window = { AudioContext: FakeContext };

const { AudioEngine } = await import('../dist/audioEngine.js');

function chain(from) {
  const kinds = [];
  for (let n = from; n; n = n.out[0]) kinds.push(n.kind === 'biquad' ? n.type : n.kind);
  return kinds;
}

test('init wires EQ before pan before gain, metered post-fader', () => {
  const ctx = new AudioEngine().init();
  const low = ctx.made.find((n) => n.type === 'lowshelf');
  assert.deepEqual(chain(low), ['lowshelf', 'peaking', 'highshelf', 'panner', 'gain', 'analyser', 'destination']);
  assert.equal(low.frequency.value, 120);
  assert.equal(ctx.made.find((n) => n.type === 'peaking').frequency.value, 1000);
  assert.equal(ctx.made.find((n) => n.type === 'highshelf').frequency.value, 8000);
  assert.equal(ctx.made.find((n) => n.kind === 'analyser').fftSize, 256);
});

test('an oscillator feeds the low shelf, and gain is set in dB', () => {
  const e = new AudioEngine();
  e.setFrequency(220);
  e.startAudio();
  const ctx = e.init();
  const osc = ctx.made.find((n) => n.kind === 'osc');
  assert.equal(osc.out[0].type, 'lowshelf');
  assert.equal(osc.frequency.value, 220);
  assert.ok(osc.started);
  e.setGain(-20);
  assert.ok(Math.abs(ctx.made.find((n) => n.kind === 'gain').gain.value - 0.1) < 1e-9);
  e.setMute(true);
  assert.equal(ctx.made.find((n) => n.kind === 'gain').gain.value, 0);
});

test('noise replaces the oscillator; stop clears playing', () => {
  const e = new AudioEngine();
  e.startAudio();
  e.setWaveform('noise');
  const ctx = e.init();
  const noise = ctx.made.find((n) => n.kind === 'noise');
  assert.ok(noise.loop && noise.started);
  assert.equal(ctx.made.find((n) => n.kind === 'osc').started, false);
  e.stopAudio();
  assert.equal(e.getState().isPlaying, false);
  assert.deepEqual(e.getAudioLevels(), { peak: 0, rms: 0 });
});

test('levels read the analyser: peak and RMS of the time-domain block', () => {
  const e = new AudioEngine();
  e.startAudio();
  const { peak, rms } = e.getAudioLevels();
  assert.ok(Math.abs(peak - 127 / 128) < 1e-9);
  assert.ok(rms > 0 && rms < peak);
});
