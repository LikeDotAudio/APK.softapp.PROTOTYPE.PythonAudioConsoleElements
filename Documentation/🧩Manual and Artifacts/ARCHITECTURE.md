# Architecture — PROTOTYPE.PythonAudioConsoleElements

## Use

| What | How |
|---|---|
| The web channel strip | Launch Pad → **Utilities** › **Widgets** → **Console Elements** (🎛), or open `index.html` from any static host — `dist/` is committed. |
| Rebuild the strip | `npm run build` — `package.json` pins `typescript` 7.0.2 (binary from the monorepo root's `node_modules`); `"type": "module"` makes `dist/` ES modules for `index.html`'s `<script type="module">`. |
| Test the strip | `npm test` → builds, then 4 `node --test` cases wire `AudioEngine` against a fake `AudioContext`. `npm run check:dist` fails on a stale committed `dist/`. |
| The archived Python showcase | `cd archive/python-snapshot && python3 Elements.py` — needs `orjson` and a display. Not part of the app. |
| The archived Python tests | `python3 -m pytest` from the repository root → 106 passed, 2 skipped, 3 xfailed. |

## The web strip

```
index.html ─▶ dist/app.js (from src/app.ts)
   knobs: EQ low/mid/high ±15 dB · pan −1…+1 · gain −40…+10 dB      (src/components/Knob.ts)
   play/stop · waveform (sine/square/sawtooth/triangle/noise) · frequency
        ▼
src/audioEngine.ts
   oscillator | looped white noise → lowshelf 120 Hz → peaking 1 kHz (Q 1) → highshelf 8 kHz
      → StereoPanner → Gain → Analyser (FFT 256) → destination
        ▼
src/components/VUMeter.ts — canvas LED meter, peak and RMS from the analyser
```

## The archived Python snapshot — `archive/python-snapshot/`

Not loaded by the page and not published (`display.json` `"publish": ["index.html", "dist"]`; the root
`.dockerignore` drops `Softapps/**/*.py`). Archived on 2026-10-30 because it imports eight packages that exist
nowhere in `PODS/`; reversible with `git mv`. See [archive/README.md](../../archive/README.md).

| Path (under `archive/python-snapshot/`) | What |
|---|---|
| `oaGuiElements/` | Tkinter widget library (faders, knobs, buttons, meters, text, images, panels) with `Tests/` |
| `oaGuiEditorWYSIWYG/` | JSON layout editor (state manager, tree, property editor, `Interface/layout_engine/overlays/`, snap logic, the one `Methods/path_resolver.py`, the rebuild publisher) with `Tests/` |
| `9_Zoo/` | JSON presentations of every widget family |
| `Elements.py` | The showcase window |
| `mock_init.py` | The stand-in for the eight sibling packages |
| `conftest.py` | The one place pytest puts the snapshot on `sys.path`; imports `mock_init`, marks the three known failures |
| `test_reg.py`, `test_mock.py` | Builders register on import; the knob assembles its UI |

### How the stand-in works (`mock_init.py`)

```
import oaGui.Core.factory.base_widget_creator
   └─ MockFinder.find_spec: root in MOCKED? and not an attribute the parent already holds?
        └─ MockLoader: a fresh package module
             ├─ SHAPES[fullname] → the named shapes (BaseWidgetCreator, CacheImageStore, CanvasButton,
             │   RegistryWidgetStore → WIDGET_REGISTRY, DeferredTaskHandler → Tk after(), event_bus,
             │   Config, WorkStealingPool.apply_batch, coerce_pixel_size, THEMES, matrix_log)
             └─ any other attribute: CapWords → a _Stub class (subclassable; class attrs → MagicMock)
                                     else   → MagicMock
```

The "not an attribute the parent holds" rule exists for `patch("oaComBroker.Core.event_bus.event_bus.publish")`:
`patch` first tries to import the dotted name as a module.

### The editor's rebuild request

`Managers/runner/mqtt_tester.py` publishes `{"layout": "<path relative to python-snapshot/>", "config": …}` on
`REBUILD_TOPIC` = `APK.audio/System/Control/UI/Rebuild` through `oaComProtocols`' `publish_payload` (the bus
adapter the rest of the tree uses). It no longer opens its own `paho` client or sends an absolute host path.
**No subscriber exists** in `PODS/`.
