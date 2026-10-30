# PROTOTYPE.PythonAudioConsoleElements

> 🧪 **Console Elements** — two prototypes of audio-console widgets in one repository: a small TypeScript / Web Audio channel strip (what the launcher opens), and a read-only snapshot of the Python/Tkinter widget library (`oaGuiElements`), its WYSIWYG editor (`oaGuiEditorWYSIWYG`) and a widget "zoo".

---

## 🧩 Architectural Role
* **Family**: Soft App prototype (`kind: web`, `class: execution`) + a Python widget-library snapshot
* **Category**: `MANAGEMENT_AND_UTILITIES` — launcher group `Utilities` › `Widgets` (id `ConsoleElements`)
* **Pipeline Stage**: none — an experiment and widget previewer, not part of a data pipeline
* **Web Portal Entry**: `display.json` → `APK:Softapps/MANAGEMENT_AND_UTILITIES/PROTOTYPE.PythonAudioConsoleElements/index.html`; declared topic `APK.audio/Gui/Display/ConsoleElements` (manifest only — the page publishes nothing)

---

## ⚙️ Repository Overview
A standalone Git repository mounted at `PODS/POD.THIN/Softapps/MANAGEMENT_AND_UTILITIES/PROTOTYPE.PythonAudioConsoleElements`.

### 1. The web channel strip — `index.html`, `src/`, `dist/`
- `src/audioEngine.ts` — Web Audio graph: source → low shelf 120 Hz → peaking 1 kHz (Q 1) → high shelf 8 kHz → stereo panner → gain → analyser (FFT 256) → output. Source is an oscillator (sine, square, sawtooth, triangle) or looped white noise; frequency is set from the page.
- `src/components/Knob.ts` — a drag knob; `src/components/VUMeter.ts` — a canvas LED meter drawing peak and RMS.
- `src/app.ts` — builds the strip: three EQ knobs (±15 dB), pan (−1…+1), gain (−40…+10 dB), the meter, play/stop, waveform select, frequency input.
- **Build**: `tsc -p .` (TypeScript from the repository root's `node_modules`; there is no `package.json` here). `dist/` is committed, so `index.html` runs without a build. `tsc --noEmit` passes.

### 2. The Python widget snapshot
- `oaGuiElements/` — the Tkinter widget library (faders, knobs, buttons, meters, text, images, backgrounds…), with its own `Tests/`.
- `oaGuiEditorWYSIWYG/` — the JSON layout editor (tree, property editor, overlays, snap logic, an MQTT tester under `Managers/runner/`), with its own `Tests/`.
- `9_Zoo/` — JSON presentations of every widget family (`Petting_Zoo.json` and numbered folders: faders, buttons, text, composite, images, indicators).
- `Elements.py` — a Tk window that walks `9_Zoo/` into nested notebooks and renders each JSON, with a button to open it in the WYSIWYG editor. Needs `orjson` and a display.
- `mock_init.py` + `conftest.py` — this tree imports seven sibling packages that are not here (`oaGui`, `oaConfigurationManager`, `oaStyle`, `oaLogging`, `oaComBroker`, `oaStateCache`, `loguru`); `mock_init.py` installs an import hook that fabricates them, and `conftest.py` installs it before pytest collects. `test_mock.py` / `test_reg.py` are scratch checks of that hook.
- **Tests**: `python3 -m pytest` from this directory — collects 102; today **49 pass, 50 fail, 3 skip**. The failures are against the mocks, not real widgets (e.g. `CacheImageStore` has no `load_from_cache`, `WorkStealingPool()` takes no arguments, `'>'` between `int` and `MagicMock`).

* **Remote Repository**: `https://github.com/LikeDotAudio/APK.softapp.PROTOTYPE.PythonAudioConsoleElements.git`

---

## 🏛 Philosophy
The principles the code follows, and where it shows them:

- **One signal path, drawn as a console reads it.** EQ before pan before gain, and the meter reads the post-fader signal. — `src/audioEngine.ts` (graph comment)
- **A widget is data.** Every zoo entry is a JSON presentation (`OcaBin`, `OcaBlock`… with multilingual descriptions), and the showcase renders the folder tree rather than a hand-written list. — `9_Zoo/`, `Elements.py` (`build_notebook_tree`)
- **Make the suite collect, and say why.** The mock hook lives in `conftest.py` because pytest imports it first; the header records that before it, 34 files failed to collect and the suite still exited 0. — `conftest.py`, `mock_init.py`
- **Keep going on an error.** The WYSIWYG launcher catches and prints a failure instead of closing the showcase; stopping the noise source swallows a node that is already stopped. — `Elements.py` (`launch_wysiwyg`), `src/audioEngine.ts` (`stopAudio`)
- **Where it does not hold:**
  - The Python tree is a read-only snapshot whose dependencies are fabricated: half its tests fail against those fabrications, so the suite measures the mocks more than the widgets.
  - `Elements.py` carries its own second copy of the mock finder (and `test_reg.py` a third) instead of importing `mock_init.py`.
  - The manifest calls the page a "Python" console-elements app; the page is TypeScript and Web Audio and shares no code with the Python tree beside it.

<!-- wiki:smoke -->
**Smoke test** — ✅ PASS 2/2 since 2026-10-30 12:51 EDT — [results](Documentation/%F0%9F%A7%A9Manual%20and%20Artifacts/SMOKE.md)
<!-- /wiki:smoke -->
