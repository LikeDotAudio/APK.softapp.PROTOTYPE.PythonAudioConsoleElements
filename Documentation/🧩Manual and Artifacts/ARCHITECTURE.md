# Architecture — PROTOTYPE.PythonAudioConsoleElements

## Use

| What | How |
|---|---|
| The web channel strip | Launch Pad → **Utilities** › **Widgets** → **Console Elements** (🎛), or open `index.html` from any static host — `dist/` is committed. |
| Rebuild the strip | `tsc -p .` with the monorepo root's `node_modules/.bin/tsc` (no `package.json` here). `tsc --noEmit -p .` passes. |
| The Python showcase | `python3 Elements.py` — needs `orjson` and a display. Walks `9_Zoo/` into nested notebooks, renders each JSON, and opens one in the WYSIWYG editor on request. |
| The Python tests | `python3 -m pytest` here → 97 passed, 3 skipped, 4 xfailed. |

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

## The Python snapshot

| Path | What |
|---|---|
| `oaGuiElements/` | Tkinter widget library (faders, knobs, buttons, meters, text, images, panels) with `Tests/` |
| `oaGuiEditorWYSIWYG/` | JSON layout editor (state manager, tree, property editor, overlays, snap logic, MQTT tester) with `Tests/` |
| `9_Zoo/` | JSON presentations of every widget family |
| `Elements.py` | The showcase window |
| `mock_init.py` | The stand-in for the eight sibling packages |
| `conftest.py` | Puts the tree on `sys.path`, imports `mock_init`, marks the three known failures |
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
