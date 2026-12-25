# PROTOTYPE.PythonAudioConsoleElements

> 🧪 **Console Elements** — a small TypeScript / Web Audio channel strip (what the launcher opens). An archived, read-only snapshot of the Python/Tkinter widget library it was once prototyped beside lives under [`archive/`](archive/README.md) and is not part of the app.

---

## 🧩 Architectural Role
* **Family**: Soft App prototype (`kind: web`, `class: execution`)
* **Category**: `MANAGEMENT_AND_UTILITIES` — launcher group `Utilities` › `Widgets` (id `ConsoleElements`)
* **Pipeline Stage**: none — an experiment, not part of a data pipeline; no network, no bus
* **Web Portal Entry**: `display.json` → `APK:Softapps/MANAGEMENT_AND_UTILITIES/PROTOTYPE.PythonAudioConsoleElements/index.html`; `"publish": ["index.html", "dist", "vendor"]` (only those ship)

---

## ⚙️ Repository Overview
A standalone Git repository mounted at `PODS/POD.THIN/Softapps/MANAGEMENT_AND_UTILITIES/PROTOTYPE.PythonAudioConsoleElements`.

### The web channel strip — `index.html`, `src/`, `dist/`
- `src/audioEngine.ts` — Web Audio graph: source → low shelf 120 Hz → peaking 1 kHz (Q 1) → high shelf 8 kHz → stereo panner → gain → analyser (FFT 256) → output. Source is an oscillator (sine, square, sawtooth, triangle) or looped white noise.
- `src/components/Knob.ts` — a drag knob; `src/components/VUMeter.ts` — a canvas LED meter drawing peak and RMS.
- `src/app.ts` — builds the strip: three EQ knobs (±15 dB), pan (−1…+1), gain (−40…+10 dB), the meter, play/stop, waveform select, frequency input.
- **Build**: `npm run build` (`package.json` pins `typescript` 7.0.2; the binary resolves from the monorepo root's `node_modules`). `"type": "module"` makes `dist/` ES modules, which is what `index.html`'s `<script type="module">` needs. `dist/` is committed.
- **Tests**: `npm test` — builds, then `node --test test/*.test.mjs` wires the engine against a fake `AudioContext` (4 pass). `npm run check:dist` fails if the committed `dist/` is stale.

### The archived Python snapshot — `archive/python-snapshot/`
`oaGuiElements`, `oaGuiEditorWYSIWYG`, `9_Zoo/`, `Elements.py`, run against `mock_init.py` because the eight packages it imports exist nowhere in `PODS/`. **Tests**: `python3 -m pytest` from this directory — **106 passed, 2 skipped, 3 xfailed** (2026-10-30; the three are strict expected failures in `conftest.py`). See [archive/README.md](archive/README.md).

* **Remote Repository**: `https://github.com/LikeDotAudio/APK.softapp.PROTOTYPE.PythonAudioConsoleElements.git`

---

## 🏛 Philosophy
- **One signal path, drawn as a console reads it.** EQ before pan before gain, and the meter reads the post-fader signal. — `src/audioEngine.ts`, `test/audioEngine.test.mjs`
- **The app is only what ships.** The launcher page is the strip; the Python snapshot is archived beside it, not mixed in, and `publish` keeps it home. — `display.json`, `archive/README.md`
- **Keep going on an error.** Stopping the noise source swallows a node that is already stopped. — `src/audioEngine.ts` (`stopAudio`)
- **Where it does not hold:** the archived Python tree proves its widgets build against `mock_init.py`'s shapes, not the real `oaGui`. The repository name still says "Python" (renaming a repo is an owner call).

## 📚 Wiki

The depth is in [Documentation/README.md](Documentation/README.md): [principles](Documentation/%F0%9F%8F%9BPhilosophy/PRINCIPLES.md), [architecture](Documentation/%F0%9F%A7%A9Manual%20and%20Artifacts/ARCHITECTURE.md), [delivery](Documentation/%F0%9F%8C%8DPublishing/DELIVERY.md).

**Docs:** [Manual](Documentation/%F0%9F%A7%A9Manual%20and%20Artifacts/MANUAL.md) · [Contracts](Documentation/%F0%9F%A4%9DStandards%20and%20Protocols/CONTRACTS.md) · [Character](Documentation/%F0%9F%8F%9BPhilosophy/CHARACTER.md) · [Development ideas](Documentation/%F0%9F%92%A1Notes%20and%20Ideas/DEVELOPMENT-IDEAS.md)

<!-- wiki:smoke -->
**Smoke test** — ✅ PASS 2/2 since 2026-11-12 00:40 EST — [results](Documentation/%F0%9F%A7%A9Manual%20and%20Artifacts/SMOKE.md)
<!-- /wiki:smoke -->
