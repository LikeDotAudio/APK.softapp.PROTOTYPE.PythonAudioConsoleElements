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
- `mock_init.py` + `conftest.py` — this tree imports eight sibling packages that are not here (`oaGui`, `oaConfigurationManager`, `oaStyle`, `oaLogging`, `oaComBroker`, `oaComProtocols`, `oaStateCache`, `loguru`). `mock_init.py` is the ONE stand-in: an import hook that builds a module for any name under them, with the shapes the tree depends on (a `BaseWidgetCreator.build`, a delivering event bus, a `Config` that answers defaults, a `CanvasButton` canvas, …). `conftest.py` installs it before pytest collects; `Elements.py` and `test_reg.py` import it too.
- **Tests**: `python3 -m pytest` from this directory — **97 passed, 3 skipped, 4 xfailed** (2026-10-30). The four are strict expected failures named in `conftest.py` (`KNOWN_FAILURES`): one is an owner decision (`StateManager.get_state()` returns its live dict on purpose), three need `oaGui`'s real widget registration.

* **Remote Repository**: `https://github.com/LikeDotAudio/APK.softapp.PROTOTYPE.PythonAudioConsoleElements.git`

---

## 🏛 Philosophy
The principles the code follows, and where it shows them:

- **One signal path, drawn as a console reads it.** EQ before pan before gain, and the meter reads the post-fader signal. — `src/audioEngine.ts` (graph comment)
- **A widget is data.** Every zoo entry is a JSON presentation (`OcaBin`, `OcaBlock`… with multilingual descriptions), and the showcase renders the folder tree rather than a hand-written list. — `9_Zoo/`, `Elements.py` (`build_notebook_tree`)
- **Make the suite collect, and say why.** The mock hook lives in `conftest.py` because pytest imports it first; the header records that before it, 34 files failed to collect and the suite still exited 0. — `conftest.py`, `mock_init.py`
- **Keep going on an error.** The WYSIWYG launcher catches and prints a failure instead of closing the showcase; stopping the noise source swallows a node that is already stopped. — `Elements.py` (`launch_wysiwyg`), `src/audioEngine.ts` (`stopAudio`)
- **One fake, shared.** The showcase and the tests import the same `mock_init.py`; a test file never writes `sys.modules` at import, because pytest imports every test file during collection. — `mock_init.py`, `test_mock.py` header
- **Where it does not hold:**
  - The Python tree is a read-only snapshot whose dependencies are stand-ins: the suite proves the widgets build against `mock_init.py`'s shapes, not against the real `oaGui`.
  - The manifest calls the page a "Python" console-elements app; the page is TypeScript and Web Audio and shares no code with the Python tree beside it.

## 📚 Wiki

The depth is in [Documentation/README.md](Documentation/README.md): [principles](Documentation/%F0%9F%8F%9BPhilosophy/PRINCIPLES.md), [architecture](Documentation/%F0%9F%A7%A9Manual%20and%20Artifacts/ARCHITECTURE.md), [delivery](Documentation/%F0%9F%8C%8DPublishing/DELIVERY.md).

<!-- wiki:smoke -->
**Smoke test** — ✅ PASS 2/2 since 2026-10-30 12:51 EDT — [results](Documentation/%F0%9F%A7%A9Manual%20and%20Artifacts/SMOKE.md)
<!-- /wiki:smoke -->
