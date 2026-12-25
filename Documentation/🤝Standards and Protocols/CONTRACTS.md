# Contracts

## Launcher (`display.json`)

`id ConsoleElements`, group `Utilities` / `Widgets`, `kind web`, `app APK:Softapps/MANAGEMENT_AND_UTILITIES/PROTOTYPE.PythonAudioConsoleElements/index.html`, `autostart false`, `publish ["index.html","dist","vendor"]`.

## Self-description

`APKSoftapp.describe` in `src/app.ts`: input signal generator; outputs speakers and levels; controls Start/Stop, Waveform, Freq, HIGH/MID/LOW, PAN, GAIN. Problems: `unsupported_browser`, `permission_denied`.

## Exported code

| Export | Members | File |
|---|---|---|
| `AudioEngine` | `init, startAudio, stopAudio, setGain, setPan, setEqHigh, setEqMid, setEqLow, setFrequency, setWaveform, setMute, getAudioLevels, getState` | `src/audioEngine.ts` |
| `KnobComponent` | `constructor(container, label, min, max, initial, unit, onChange)`, `setValue` | `src/components/Knob.ts` |
| `VUMeterComponent` | `constructor(container, getLevels)`, `start`, `stop` | `src/components/VUMeter.ts` |
| Types | `ConsoleChannelState`, `KnobChangeCallback`, `FaderChangeCallback`, `ButtonToggleCallback` | `src/types.ts` |

## Audio graph

source -> lowshelf 120 Hz -> peaking 1000 Hz (Q 1) -> highshelf 8000 Hz -> stereo panner -> gain -> analyser (FFT 256) -> output. Kept by `test/audioEngine.test.mjs`.

## Standards and files

Web Audio API; ES modules (`"type": "module"`, `tsc` to `dist/`, target ES2022). Shared files: `vendor/apk-contracts/`, `vendor/apk-softapp/`, `/APK:OS/vendor/apk-contracts/apk-tokens.css`.

## Commands (`package.json`)

`npm run build`, `npm test` (4 tests), `npm run check:dist`.

## Archive

- NODE.BareMetal `/api/frames/grabbag` reads the `sample.json` files under `archive/python-snapshot/oaGuiElements/`.
- The archived editor publishes `{"layout","config"}` on `APK.audio/System/Control/UI/Rebuild`; no code subscribes (`archive/README.md`).
- The archived status light subscribes to `APK.audio/Gui/Global/Header/StatusLight`, and also to the widget's own `path` (`archive/python-snapshot/oaGuiElements/Core/special/status_light/Core/status_light.py:65-76`).
- Archived widgets that have a topic subscribe to it through `subscriber_router.subscribe_to_topic` (for example `archive/python-snapshot/oaGuiElements/Core/Knobs/knob/Core/knob.py:133`). The topic comes from the widget layout.
- Archive commands: `python3 -m pytest`, `python3 Elements.py`, `python3 -m oaGuiElements.Entry` (`archive/README.md`). Test variable: `APKAUDIO_LOG_PATH`.
