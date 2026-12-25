# Contracts

## Launcher (`display.json`)

`id ConsoleElements`, group `Utilities` / `Widgets`, `kind web`, `app APK:Softapps/MANAGEMENT_AND_UTILITIES/PROTOTYPE.PythonAudioConsoleElements/index.html`, `autostart false`, `publish ["index.html","dist","vendor"]`.

## Self-description

`APKSoftapp.describe` in `src/app.ts`: input signal generator; outputs speakers and levels; controls Start/Stop, Waveform, Freq, HIGH/MID/LOW, PAN, GAIN. Problems: `unsupported_browser`, `permission_denied`.

## Exported code

| Export | Members | File |
|---|---|---|
| `AudioEngine` | `init, startAudio, stopAudio, setGain, setPan, setEqHigh, setEqMid, setEqLow, setFrequency, setWaveform, setMute, getAudioLevels, getState` | `src/audioEngine.ts:3-196` |
| `KnobComponent` | `constructor(container, label, min, max, initial, unit, onChange)`, `setValue` | `src/components/Knob.ts:18-105` |
| `VUMeterComponent` | `constructor(container, getLevels)`, `start`, `stop` | `src/components/VUMeter.ts:8-43` |
| Types | `ConsoleChannelState`, `KnobChangeCallback`, `FaderChangeCallback`, `ButtonToggleCallback` | `src/types.ts:1-16` |

## Audio graph

source -> lowshelf 120 Hz -> peaking 1000 Hz (Q 1) -> highshelf 8000 Hz -> stereo panner -> gain -> analyser (FFT 256) -> output. Kept by `src/audioEngine.ts:27-58` and `test/audioEngine.test.mjs:43-51`.

## Controls and values

| Control | Range / values | Kept by |
|---|---|---|
| HIGH, MID, LOW | -15 to +15 dB, start 0 | `src/app.ts:57-59` |
| PAN | -1 to 1, start 0 | `src/app.ts:63` |
| GAIN | -40 to +10 dB, start 0; linear gain = 10^(dB/20), mute gives 0 | `src/app.ts:67`, `src/audioEngine.ts:167-171` |
| Frequency | 100 to 2000 Hz, start 440 | `index.html:198` |
| Waveform | `sine, square, sawtooth, triangle, noise` (noise is a 2 s looped random buffer) | `index.html:188-194`, `src/audioEngine.ts:75-93` |
| Knob input | vertical drag (full range in 200 px) or mouse wheel (1/50 of the range for each step); no keyboard input | `src/components/Knob.ts:66-98` |
| Meter | `getAudioLevels()` gives `{peak, rms}` from 0 to 1; 24 segments, amber above 0.7, red above 0.88 | `src/audioEngine.ts:173-192`, `src/components/VUMeter.ts:55-73` |

`ConsoleChannelState` fields: `gainDb, pan, eqHighDb, eqMidDb, eqLowDb, mute, solo, frequencyHz, waveform, isPlaying`. The page has no control for `mute`; no code reads `solo`. The page needs the element ids `channel-strip`, `vu-meter-container`, `play-btn`, `waveform-select`, `freq-input`, `freq-val` (`src/app.ts:39-43, 114`). It stores nothing in the browser and calls no network API.

## Standards and files

Web Audio API; ES modules (`"type": "module"`, `tsc` to `dist/`, target ES2022). Shared files: `vendor/apk-contracts/`, `vendor/apk-softapp/`, `/APK:OS/vendor/apk-contracts/apk-tokens.css`.

## Commands (`package.json`)

`npm run build`, `npm test` (4 tests), `npm run check:dist` (fails when `dist/` differs from a new build) (`package.json`). TypeScript 7.0.2.

## Archive

- Command words: `oaGuiElements/Entry.py:72-82` takes `start`, `stop`, `status`, `test` (no word means `start`); `oaGuiElements/Core/graphing/Entry.py:112-127` takes `--start`, `--stop`, `--status`; `oaGuiEditorWYSIWYG/Entry.py:98-156` takes `--status`, `--test`, `--start` or a JSON layout path.
- Widgets send values through `state_mirror_engine.publish_command(topic, json)`, for example `oaGuiElements/Core/input/listbox/Core/listbox_sync_engine.py:50` (`{"value": bool, "timestamp": seconds}`). The topic comes from the layout path.
- The editor has its own in-process event names: `STATE_UPDATED, FOCUS_REQUESTED, ADD_COMPONENT_REQUESTED, COMPONENT_DRAGGING, COMPONENT_DROPPED, CHANGES_PENDING` (`oaGuiEditorWYSIWYG/Core/state.py:83-354` and the tabs). The paths in this list and the two bullets above are below `archive/python-snapshot/`.

- NODE.BareMetal `/api/frames/grabbag` reads the `sample.json` files under `archive/python-snapshot/oaGuiElements/`.
- The archived editor publishes `{"layout","config"}` on `APK.audio/System/Control/UI/Rebuild`; no code subscribes (`archive/README.md`).
- The archived status light subscribes to `APK.audio/Gui/Global/Header/StatusLight`, and also to the widget's own `path` (`archive/python-snapshot/oaGuiElements/Core/special/status_light/Core/status_light.py:65-76`).
- Archived widgets that have a topic subscribe to it through `subscriber_router.subscribe_to_topic` (for example `archive/python-snapshot/oaGuiElements/Core/Knobs/knob/Core/knob.py:133`). The topic comes from the widget layout.
- Archive commands: `python3 -m pytest`, `python3 Elements.py`, `python3 -m oaGuiElements.Entry` (`archive/README.md`). Test variable: `APKAUDIO_LOG_PATH`.

## Audit coverage

Read line by line: `src/app.ts`, `src/audioEngine.ts`, `src/components/Knob.ts`, `src/components/VUMeter.ts`, `src/types.ts`, `test/audioEngine.test.mjs`, `index.html`, `display.json`, `package.json`, `tsconfig.json`, `.gitignore`, `archive/README.md`, this page.

NOT read line by line: the archived Python snapshot under `archive/python-snapshot/` (661 `.py` files, about 37 000 lines), its `.htm`/`.html` pages and its widget `.json` files. It was only searched (publish and subscribe calls, topics, environment names, `sys.argv`), and a few lines of the two `Entry.py` files were read. The archive rows above can be incomplete. Also not read: `dist/` (build output), `vendor/`, `README.md`, the other generated pages. The tests were not run.
