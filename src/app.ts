import { AudioEngine } from './audioEngine.js';
import { KnobComponent } from './components/Knob.js';
import { VUMeterComponent } from './components/VUMeter.js';

const audio = new AudioEngine();

document.addEventListener('DOMContentLoaded', () => {
    const channelContainer = document.getElementById('channel-strip');
    const vuContainer = document.getElementById('vu-meter-container');
    const playBtn = document.getElementById('play-btn') as HTMLButtonElement | null;
    const waveformSelect = document.getElementById('waveform-select') as HTMLSelectElement | null;
    const freqInput = document.getElementById('freq-input') as HTMLInputElement | null;

    if (!channelContainer || !vuContainer) return;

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
                audio.startAudio();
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
