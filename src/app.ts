import { AudioEngine } from './audioEngine.js';
import { KnobComponent } from './components/Knob.js';
import { VUMeterComponent } from './components/VUMeter.js';

/* apk-softapp.js (vendor/apk-softapp/, a classic script loaded before this
   module) — only what this page calls. Absent, the page still works. */
interface SoftappSdk {
    describe(spec: object): unknown;
    showProblem(p: unknown, opts?: object): unknown;
}
const sdk = (window as unknown as { APKSoftapp?: SoftappSdk }).APKSoftapp;

const audio = new AudioEngine();

function describeApp(): void {
    sdk?.describe({
        name: 'Console Elements',
        does: 'A Web Audio channel strip: a test signal through a 3-band EQ, pan and gain into a peak / RMS meter.',
        inputs: [
            { name: 'signal generator', from: 'this page (sine, square, saw, triangle or white noise, 100 – 2000 Hz)', kind: 'audio' }
        ],
        outputs: [
            { name: 'the processed signal', to: 'this computer\'s speakers (the browser\'s audio output)', kind: 'audio' },
            { name: 'peak / RMS levels', to: 'the LED meter' }
        ],
        controls: [
            { name: 'Start / Stop Audio Signal', how: 'starts or stops the generator (the browser needs this click before it plays sound)' },
            { name: 'Waveform', how: 'picks the generator\'s shape' },
            { name: 'Freq', how: 'sets the tone\'s frequency' },
            { name: 'HIGH / MID / LOW knobs', how: '±15 dB at 8 kHz, 1 kHz and 120 Hz' },
            { name: 'PAN', how: 'left to right' },
            { name: 'GAIN', how: '-40 to +10 dB master gain' }
        ],
        problems: ['unsupported_browser', 'permission_denied']
    });
}

document.addEventListener('DOMContentLoaded', () => {
    const channelContainer = document.getElementById('channel-strip');
    const vuContainer = document.getElementById('vu-meter-container');
    const playBtn = document.getElementById('play-btn') as HTMLButtonElement | null;
    const waveformSelect = document.getElementById('waveform-select') as HTMLSelectElement | null;
    const freqInput = document.getElementById('freq-input') as HTMLInputElement | null;

    if (!channelContainer || !vuContainer) return;
    describeApp();

    // Build Channel Strip Elements
    const eqGroup = document.createElement('div');
    eqGroup.className = 'console-group';

    const eqTitle = document.createElement('div');
    eqTitle.className = 'console-group-title';
    eqTitle.textContent = '3-BAND EQ';
    eqGroup.appendChild(eqTitle);

    new KnobComponent(eqGroup, 'HIGH (8kHz)', -15, 15, 0, ' dB', val => audio.setEqHigh(val));
    new KnobComponent(eqGroup, 'MID (1kHz)', -15, 15, 0, ' dB', val => audio.setEqMid(val));
    new KnobComponent(eqGroup, 'LOW (120Hz)', -15, 15, 0, ' dB', val => audio.setEqLow(val));

    const panGroup = document.createElement('div');
    panGroup.className = 'console-group';
    new KnobComponent(panGroup, 'PAN', -1, 1, 0, '', val => audio.setPan(val));

    const masterGroup = document.createElement('div');
    masterGroup.className = 'console-group';
    new KnobComponent(masterGroup, 'GAIN', -40, 10, 0, ' dB', val => audio.setGain(val));

    channelContainer.appendChild(eqGroup);
    channelContainer.appendChild(panGroup);
    channelContainer.appendChild(masterGroup);

    // VU Meter
    new VUMeterComponent(vuContainer, () => audio.getAudioLevels());

    // Controls
    if (playBtn) {
        playBtn.onclick = () => {
            const state = audio.getState();
            if (state.isPlaying) {
                audio.stopAudio();
                playBtn.textContent = '▶ Start Audio Signal';
                playBtn.classList.remove('active');
            } else {
                try {
                    audio.startAudio();
                } catch (err) {
                    const noWebAudio = !(window.AudioContext || (window as any).webkitAudioContext);
                    sdk?.showProblem(noWebAudio ? 'unsupported_browser' : err, {
                        subject: 'the test signal',
                        detail: noWebAudio ? 'this browser has no Web Audio (AudioContext)' : undefined,
                        fix: ['Open the page in a current Chrome, Edge, Firefox or Safari, then press Start again.'],
                        onRetry: () => playBtn.click()
                    });
                    if (!sdk) throw err;
                    return;
                }
                playBtn.textContent = '■ Stop Audio Signal';
                playBtn.classList.add('active');
            }
        };
    }

    if (waveformSelect) {
        waveformSelect.onchange = () => {
            audio.setWaveform(waveformSelect.value as OscillatorType | 'noise');
        };
    }

    if (freqInput) {
        freqInput.oninput = () => {
            const freq = Number(freqInput.value);
            audio.setFrequency(freq);
            const freqValDisplay = document.getElementById('freq-val');
            if (freqValDisplay) freqValDisplay.textContent = `${freq} Hz`;
        };
    }
});
