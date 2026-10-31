import { ConsoleChannelState } from './types.js';

export class AudioEngine {
    private ctx: AudioContext | null = null;
    private osc: OscillatorNode | null = null;
    private noiseNode: AudioBufferSourceNode | null = null;
    private gainNode: GainNode | null = null;
    private pannerNode: StereoPannerNode | null = null;
    private eqHigh: BiquadFilterNode | null = null;
    private eqMid: BiquadFilterNode | null = null;
    private eqLow: BiquadFilterNode | null = null;
    private analyser: AnalyserNode | null = null;

    private state: ConsoleChannelState = {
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

    public init(): AudioContext {
        if (!this.ctx) {
            const AudioCtxClass = window.AudioContext || (window as any).webkitAudioContext;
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

    public startAudio(): void {
        this.init();
        if (this.state.isPlaying) return;

        this.stopAudio();

        if (!this.ctx || !this.eqLow) return;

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
        } else {
            this.osc = this.ctx.createOscillator();
            this.osc.type = this.state.waveform as OscillatorType;
            this.osc.frequency.value = this.state.frequencyHz;
            this.osc.connect(this.eqLow);
            this.osc.start();
        }

        this.state.isPlaying = true;
        this.updateAudioParams();
    }

    public stopAudio(): void {
        if (this.osc) {
            try { this.osc.stop(); this.osc.disconnect(); } catch (e) {}
            this.osc = null;
        }
        if (this.noiseNode) {
            try { this.noiseNode.stop(); this.noiseNode.disconnect(); } catch (e) {}
            this.noiseNode = null;
        }
        this.state.isPlaying = false;
    }

    public setGain(gainDb: number): void {
        this.state.gainDb = gainDb;
        this.updateAudioParams();
    }

    public setPan(pan: number): void {
        this.state.pan = pan;
        if (this.pannerNode && this.ctx) {
            this.pannerNode.pan.setValueAtTime(pan, this.ctx.currentTime);
        }
    }

    public setEqHigh(db: number): void {
        this.state.eqHighDb = db;
        if (this.eqHigh && this.ctx) {
            this.eqHigh.gain.setValueAtTime(db, this.ctx.currentTime);
        }
    }

    public setEqMid(db: number): void {
        this.state.eqMidDb = db;
        if (this.eqMid && this.ctx) {
            this.eqMid.gain.setValueAtTime(db, this.ctx.currentTime);
        }
    }

    public setEqLow(db: number): void {
        this.state.eqLowDb = db;
        if (this.eqLow && this.ctx) {
            this.eqLow.gain.setValueAtTime(db, this.ctx.currentTime);
        }
    }

    public setFrequency(freq: number): void {
        this.state.frequencyHz = freq;
        if (this.osc && this.ctx) {
            this.osc.frequency.setValueAtTime(freq, this.ctx.currentTime);
        }
    }

    public setWaveform(waveform: OscillatorType | 'noise'): void {
        const wasPlaying = this.state.isPlaying;
        this.state.waveform = waveform;
        if (wasPlaying) {
            // startAudio() returns early while isPlaying, so stop first or the
            // old source keeps sounding (test/audioEngine.test.mjs).
            this.stopAudio();
            this.startAudio();
        }
    }

    public setMute(mute: boolean): void {
        this.state.mute = mute;
        this.updateAudioParams();
    }

    private updateAudioParams(): void {
        if (!this.gainNode || !this.ctx) return;
        const targetGain = this.state.mute ? 0 : Math.pow(10, this.state.gainDb / 20);
        this.gainNode.gain.setValueAtTime(targetGain, this.ctx.currentTime);
    }

    public getAudioLevels(): { peak: number; rms: number } {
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
            if (abs > maxPeak) maxPeak = abs;
            sumSquares += normalized * normalized;
        }

        const rms = Math.sqrt(sumSquares / data.length);
        return { peak: maxPeak, rms };
    }

    public getState(): ConsoleChannelState {
        return { ...this.state };
    }
}
