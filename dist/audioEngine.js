export class AudioEngine {
    ctx = null;
    osc = null;
    noiseNode = null;
    gainNode = null;
    pannerNode = null;
    eqHigh = null;
    eqMid = null;
    eqLow = null;
    analyser = null;
    state = {
        gainDb: 0,
        pan: 0,
        eqHighDb: 0,
        eqMidDb: 0,
        eqLowDb: 0,
        mute: false,
        solo: false,
        frequencyHz: 440,
        waveform: 'sine',
        isPlaying: false
    };
    init() {
        if (!this.ctx) {
            const AudioCtxClass = window.AudioContext || window.webkitAudioContext;
            this.ctx = new AudioCtxClass();
            this.gainNode = this.ctx.createGain();
            this.pannerNode = this.ctx.createStereoPanner();
            this.eqHigh = this.ctx.createBiquadFilter();
            this.eqHigh.type = 'highshelf';
            this.eqHigh.frequency.value = 8000;
            this.eqMid = this.ctx.createBiquadFilter();
            this.eqMid.type = 'peaking';
            this.eqMid.frequency.value = 1000;
            this.eqMid.Q.value = 1.0;
            this.eqLow = this.ctx.createBiquadFilter();
            this.eqLow.type = 'lowshelf';
            this.eqLow.frequency.value = 120;
            this.analyser = this.ctx.createAnalyser();
            this.analyser.fftSize = 256;
            // Audio Graph: Source -> eqLow -> eqMid -> eqHigh -> Panner -> Gain -> Analyser -> Destination
            this.eqLow.connect(this.eqMid);
            this.eqMid.connect(this.eqHigh);
            this.eqHigh.connect(this.pannerNode);
            this.pannerNode.connect(this.gainNode);
            this.gainNode.connect(this.analyser);
            this.analyser.connect(this.ctx.destination);
        }
        if (this.ctx.state === 'suspended') {
            this.ctx.resume();
        }
        return this.ctx;
    }
    startAudio() {
        this.init();
        if (this.state.isPlaying)
            return;
        this.stopAudio();
        if (!this.ctx || !this.eqLow)
            return;
        if (this.state.waveform === 'noise') {
            const bufferSize = this.ctx.sampleRate * 2;
            const buffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
            const data = buffer.getChannelData(0);
            for (let i = 0; i < bufferSize; i++) {
                data[i] = Math.random() * 2 - 1;
            }
            this.noiseNode = this.ctx.createBufferSource();
            this.noiseNode.buffer = buffer;
            this.noiseNode.loop = true;
            this.noiseNode.connect(this.eqLow);
            this.noiseNode.start();
        }
        else {
            this.osc = this.ctx.createOscillator();
            this.osc.type = this.state.waveform;
            this.osc.frequency.value = this.state.frequencyHz;
            this.osc.connect(this.eqLow);
            this.osc.start();
        }
        this.state.isPlaying = true;
        this.updateAudioParams();
    }
    stopAudio() {
        if (this.osc) {
            try {
                this.osc.stop();
                this.osc.disconnect();
            }
            catch (e) { }
            this.osc = null;
        }
        if (this.noiseNode) {
            try {
                this.noiseNode.stop();
                this.noiseNode.disconnect();
            }
            catch (e) { }
            this.noiseNode = null;
        }
        this.state.isPlaying = false;
    }
    setGain(gainDb) {
        this.state.gainDb = gainDb;
        this.updateAudioParams();
    }
    setPan(pan) {
        this.state.pan = pan;
        if (this.pannerNode && this.ctx) {
            this.pannerNode.pan.setValueAtTime(pan, this.ctx.currentTime);
        }
    }
    setEqHigh(db) {
        this.state.eqHighDb = db;
        if (this.eqHigh && this.ctx) {
            this.eqHigh.gain.setValueAtTime(db, this.ctx.currentTime);
        }
    }
    setEqMid(db) {
        this.state.eqMidDb = db;
        if (this.eqMid && this.ctx) {
            this.eqMid.gain.setValueAtTime(db, this.ctx.currentTime);
        }
    }
    setEqLow(db) {
        this.state.eqLowDb = db;
        if (this.eqLow && this.ctx) {
            this.eqLow.gain.setValueAtTime(db, this.ctx.currentTime);
        }
    }
    setFrequency(freq) {
        this.state.frequencyHz = freq;
        if (this.osc && this.ctx) {
            this.osc.frequency.setValueAtTime(freq, this.ctx.currentTime);
        }
    }
    setWaveform(waveform) {
        const wasPlaying = this.state.isPlaying;
        this.state.waveform = waveform;
        if (wasPlaying) {
            // startAudio() returns early while isPlaying, so stop first or the
            // old source keeps sounding (test/audioEngine.test.mjs).
            this.stopAudio();
            this.startAudio();
        }
    }
    setMute(mute) {
        this.state.mute = mute;
        this.updateAudioParams();
    }
    updateAudioParams() {
        if (!this.gainNode || !this.ctx)
            return;
        const targetGain = this.state.mute ? 0 : Math.pow(10, this.state.gainDb / 20);
        this.gainNode.gain.setValueAtTime(targetGain, this.ctx.currentTime);
    }
    getAudioLevels() {
        if (!this.analyser || !this.state.isPlaying || this.state.mute) {
            return { peak: 0, rms: 0 };
        }
        const data = new Uint8Array(this.analyser.frequencyBinCount);
        this.analyser.getByteTimeDomainData(data);
        let sumSquares = 0;
        let maxPeak = 0;
        for (let i = 0; i < data.length; i++) {
            const normalized = (data[i] - 128) / 128;
            const abs = Math.abs(normalized);
            if (abs > maxPeak)
                maxPeak = abs;
            sumSquares += normalized * normalized;
        }
        const rms = Math.sqrt(sumSquares / data.length);
        return { peak: maxPeak, rms };
    }
    getState() {
        return { ...this.state };
    }
}
